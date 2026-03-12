import datetime
import json
import os
import traceback

import whisper
from celery import shared_task
from django.conf import settings

from .models import TranscriptionTask


def format_timestamp(seconds):
    """Convert seconds to SRT timestamp format (HH:MM:SS,mmm)"""
    td = datetime.timedelta(seconds=seconds)
    total_seconds = int(td.total_seconds())
    hours = total_seconds // 3600
    minutes = (total_seconds % 3600) // 60
    seconds = total_seconds % 60
    milliseconds = int(td.microseconds / 1000)
    return f"{hours:02d}:{minutes:02d}:{seconds:02d},{milliseconds:03d}"

def generate_srt(segments):
    """Generate SRT content from Whisper segments"""
    srt_content = ""
    for i, segment in enumerate(segments):
        start = format_timestamp(segment['start'])
        end = format_timestamp(segment['end'])
        text = segment['text'].strip()
        srt_content += f"{i + 1}\n{start} --> {end}\n{text}\n\n"
    return srt_content

@shared_task(bind=True, queue='whisper')
def transcribe_video_task(self, task_id):
    try:
        task = TranscriptionTask.objects.get(id=task_id)
        task.status = TranscriptionTask.Status.PROCESSING
        task.save()
        
        video_path = task.video_file.path
        if not os.path.exists(video_path):
            raise FileNotFoundError(f"Video file not found: {video_path}")
            
        # Load Whisper model
        # Using 'base' model for speed/accuracy balance in dev. 
        # In prod, might want 'large' or configurable.
        model = whisper.load_model("base")
        
        # Transcribe
        result = model.transcribe(video_path, language=None if task.language == 'auto' else task.language)
        
        task.detected_language = result.get('language', '')
        task.result_json = result
        
        # Generate subtitles
        segments = result['segments']
        srt_content = generate_srt(segments)
        
        # Save SRT file (Original Language)
        base_name = os.path.splitext(os.path.basename(task.original_filename))[0]
        output_dir = os.path.join(settings.MEDIA_ROOT, 'whisper', 'subtitles')
        os.makedirs(output_dir, exist_ok=True)
        
        srt_filename = f"{task.id}_{base_name}_{task.detected_language}.srt"
        srt_path = os.path.join(output_dir, srt_filename)
        
        with open(srt_path, 'w', encoding='utf-8') as f:
            f.write(srt_content)
            
        rel_path = os.path.join('whisper', 'subtitles', srt_filename)
        
        if task.detected_language == 'zh':
            task.subtitle_cn = rel_path
        elif task.detected_language == 'en':
            task.subtitle_en = rel_path
            
        # Try to translate to English if not English
        if task.detected_language != 'en':
            try:
                result_en = model.transcribe(video_path, task='translate')
                segments_en = result_en['segments']
                srt_content_en = generate_srt(segments_en)
                
                srt_filename_en = f"{task.id}_{base_name}_en.srt"
                srt_path_en = os.path.join(output_dir, srt_filename_en)
                
                with open(srt_path_en, 'w', encoding='utf-8') as f:
                    f.write(srt_content_en)
                
                task.subtitle_en = os.path.join('whisper', 'subtitles', srt_filename_en)
            except Exception as e:
                print(f"Translation failed: {e}")

        # If we have both, maybe set bilingual to original
        if not task.subtitle_bilingual:
             task.subtitle_bilingual = rel_path

        task.status = TranscriptionTask.Status.COMPLETED
        task.save()
        
    except Exception as e:
        error_msg = str(e)
        traceback.print_exc()
        try:
            task = TranscriptionTask.objects.get(id=task_id)
            task.status = TranscriptionTask.Status.FAILED
            task.error_message = error_msg
            task.save()
        except TranscriptionTask.DoesNotExist:
            pass

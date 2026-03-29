import os
import sys
import time
import subprocess
import concurrent.futures
import fal_client
import re
import shutil
import requests
from dotenv import load_dotenv

load_dotenv()

TEMP_DIR = os.path.join(os.getcwd(), "temp_shorts")
os.makedirs(TEMP_DIR, exist_ok=True)

# 1. 8-Sentence Script
SCRIPT_TEXT = """우리는 남양주 백병원입니다.
첨단 스마트병원으로의 도약을 준비합니다.
접수부터 진료까지 AI가 모든 것을 지원합니다.
최첨단 로봇 수술과 정밀 의료로 완치율을 극대화합니다.
환자 한 분 한 분의 데이터를 AI가 실시간으로 분석합니다.
가장 빠르고 정확한 회복 플랜을 제시합니다.
의료진과 AI가 협력하여 생명을 구하는 진짜 스마트 병원.
우리는 완전히 다른 차원의 치유 경험을 약속합니다."""

BASE_PROMPTS = [
    "Vertical 9:16, A futuristic hospital exterior with sleek glass design, bright morning light",
    "Vertical 9:16, A highly detailed modern hospital reception, AI holograms assisting patients",
    "Vertical 9:16, An AI screen displaying glowing digital medical data, high tech, cinematic, hospital",
    "Vertical 9:16, Advanced robotic surgical arm in a glowing operating room",
    "Vertical 9:16, A doctor looking at a glowing holographic patient chart",
    "Vertical 9:16, A patient comfortably resting in a high-tech healing pod, soft glowing lights",
    "Vertical 9:16, A human doctor and an AI humanoid shaking hands in a bright hospital hallway",
    "Vertical 9:16, The futuristic smart hospital at sunset, glowing golden lights"
]

def run_cmd(cmd):
    try:
        subprocess.run(cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, encoding='utf-8', errors='replace')
    except subprocess.CalledProcessError as e:
        print(f"❌ 명령어 실패: {' '.join(cmd)}\n{e.stderr}")
        raise

# 안정성을 위한 자동 재시도 래퍼 함수 (Fault Tolerance)
def call_with_retry(func, *args, **kwargs):
    retries = 3
    delay = 5
    for attempt in range(retries):
        try:
            return func(*args, **kwargs)
        except Exception as e:
            if attempt < retries - 1:
                print(f"⚠️ [API 재시도 {attempt+1}/{retries}]: 통신 불안정. {delay}초 후 다시 시도합니다... ({e})")
                time.sleep(delay)
            else:
                print(f"❌ 최대 재시도 횟수 초과. 에러: {e}")
                raise

def _sync_generate_image(prompt):
    return fal_client.subscribe(
        "fal-ai/flux/schnell",
        arguments={"prompt": prompt, "image_size": "portrait_16_9"}
    )

def generate_image_only(prompt, index):
    print(f"🎨 [{index+1}/8] 썸네일 이미지 생성 중 (FAI.AI Flux)...")
    result = call_with_retry(_sync_generate_image, prompt)
    img_url = result['images'][0]['url']
    
    img_path = os.path.join(TEMP_DIR, f"scene_{index:03d}.jpg")
    img_data = requests.get(img_url).content
    with open(img_path, "wb") as f:
        f.write(img_data)
    return img_url, img_path

def _sync_convert_video(image_url):
    return fal_client.subscribe(
        "fal-ai/luma-dream-machine/ray-2/image-to-video",
        arguments={
            "prompt": "Cinematic pan, dynamic smooth motion, highly detailed, moving camera",
            "image_url": image_url
        }
    )

def convert_to_video(image_url, index):
    print(f"🎥 [{index+1}/8] FAI.AI Luma 동영상 렌더링 서버 투입 (5초 클립)...")
    result = call_with_retry(_sync_convert_video, image_url)
    
    vid_url = result['video']['url']
    download_path = os.path.join(TEMP_DIR, f"fai_scene_{index:03d}.mp4")
    print(f"⬇️ [{index+1}/8] FAI 완성본 비디오 다운로드 중...")
    resp = requests.get(vid_url)
    with open(download_path, "wb") as f:
        f.write(resp.content)
    
    standard_path = os.path.join(TEMP_DIR, f"standard_scene_{index:03d}.mp4")
    run_cmd([
        "ffmpeg", "-y", "-i", download_path, "-vf", "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=25",
        "-c:v", "libx264", "-preset", "fast", "-crf", "23", "-an", standard_path
    ])
    return standard_path

def _sync_generate_bgm(prompt):
    return fal_client.subscribe(
        "fal-ai/stable-audio",
        arguments={"prompt": prompt, "seconds_total": 45}
    )

def generate_ai_bgm(prompt):
    bgm_path = os.path.join(TEMP_DIR, "ai_bgm.wav")
    print("🎵 AI 자동 작곡 엔진 (Stable Audio) 가동 중... (약 20초 소요)")
    result = call_with_retry(_sync_generate_bgm, prompt)
    audio_url = result['audio_file']['url']
    
    resp = requests.get(audio_url)
    with open(bgm_path, "wb") as f:
        f.write(resp.content)
    return bgm_path

def main():
    print("🌟 [모드 3 Pro] 완전 동적 FAI.AI 파이프라인 (인터랙티브 자동화)")
    print("-" * 50)
    
    # 1. 스타일 선택
    print("🎨 어떤 스타일로 영상을 제작하시겠어요?")
    print("   1: 실사 (Photorealistic, 최고급 영화 느낌)")
    print("   2: 지브리 애니메이션 (Studio Ghibli style, 따뜻한 색감)")
    style_choice = input("👉 선택 (1 또는 2): ").strip()
    
    style_suffix = ", photorealistic, highly detailed, cinematic, 8k, masterpiece"
    bgm_prompt = "Cinematic sophisticated background music, inspiring, modern medical innovation, slow ambient"
    
    if style_choice == "2":
        style_suffix = ", Studio Ghibli style, anime, beautiful, vivid colors, masterpiece, highly detailed background"
        bgm_prompt = "Studio Ghibli style orchestrated background music, piano and strings, warm, emotional, masterpiece, ambient"
        
    PROMPTS = [p + style_suffix for p in BASE_PROMPTS]

    # 2. BGM 선택
    print("\n🎵 배경음악(BGM)을 영상에 포함하시겠습니까?")
    print("   1: 포함 안함 (나레이션만)")
    print("   2: 백색 소음 (Pink Noise - 안정감 있고 꽉 찬 소리)")
    print("   3: AI 자동 작곡 (Stable Audio - 선택한 테마에 맞춘 고품질 전용 BGM 즉석 생성!)")
    bgm_choice = input("👉 선택 (1, 2, 또는 3): ").strip()
    
    print("-" * 50)
    
    # 3. TTS 
    audio_wav = os.path.join(TEMP_DIR, "tts_audio.wav")
    sub_vtt = os.path.join(TEMP_DIR, "subtitles.vtt")
    sub_srt = os.path.join(TEMP_DIR, "subtitles.srt")
    
    script_file = os.path.join(TEMP_DIR, "script.txt")
    with open(script_file, "w", encoding="utf-8") as f:
        f.write(SCRIPT_TEXT)
        
    print("🎙️ 대본 분석 및 나레이션·자막 생성 중...")
    edge_tts_path = r"c:\users\sunjo\appdata\roaming\python\python312\Scripts\edge-tts.exe"
    if not os.path.exists(edge_tts_path):
        edge_tts_path = "edge-tts"
    run_cmd([edge_tts_path, "-f", script_file, "--voice", "ko-KR-InJoonNeural", "--write-media", audio_wav, "--write-subtitles", sub_vtt])
    
    # VTT -> SRT (Robust Regex)
    with open(sub_vtt, "r", encoding="utf-8") as f:
        vtt_content = f.read()
    
    vtt_content = re.sub(r'WEBVTT.*?\n', '', vtt_content, flags=re.DOTALL)
    pattern = r'(\d{2}:\d{2}:\d{2}[.,]\d{3})\s*-->\s*(\d{2}:\d{2}:\d{2}[.,]\d{3})\s*\n(.*?)(?=\n\n|\Z|\n\d+\n)'
    matches = re.findall(pattern, vtt_content, flags=re.DOTALL)
    
    srt_lines = []
    for i, m in enumerate(matches, 1):
        start = m[0].replace('.', ',')
        end = m[1].replace('.', ',')
        content = m[2].strip()
        srt_lines.append(f"{i}\n{start} --> {end}\n{content}\n")

    with open(sub_srt, "w", encoding="utf-8-sig") as f:
        f.write("\n".join(srt_lines))
        
    # 복사본 저장 (ffmpeg 자막 인식용)
    shutil.copy(sub_srt, "sub.srt")
                
    # 4. 이미지 & AI BGM 병렬 생성
    print("\n🌩️ 지정된 테마로 FAI.AI 슈퍼컴퓨터에서 핵심 소스를 생성 중입니다...")
    
    results_images = [None] * 8
    ai_bgm_path = None
    
    with concurrent.futures.ThreadPoolExecutor(max_workers=9) as executor:
        # 이미지 태스크
        futures_img = {executor.submit(generate_image_only, PROMPTS[i], i): i for i in range(8)}
        
        # BGM 선택 3인 경우 BGM 동시 작곡
        future_bgm = None
        if bgm_choice == "3":
            future_bgm = executor.submit(generate_ai_bgm, bgm_prompt)
            
        for future in concurrent.futures.as_completed(futures_img):
            idx = futures_img[future]
            try:
                url, path = future.result()
                results_images[idx] = url
            except Exception as e:
                print(f"❌ [{idx+1}/8] 이미지 생성 최종 실패: {e}")
                
        if future_bgm:
            try:
                ai_bgm_path = future_bgm.result()
                print("✅ 맞춤형 AI 배경음악 작곡 완료!")
            except Exception as e:
                print(f"⚠️ AI 음악 생성 실패 (기본으로 전환됨): {e}")

    # 5. 사용자 컨펌 게이트 (비용 보호)
    print("\n✅ 대본 문서 및 썸네일 8장의 핵심 이미지가 생성되었습니다!")
    print("대본 내용과 이미지 스타일이 마음에 드는지 확인해주세요.")
    
    try:
        os.startfile(TEMP_DIR)
    except:
        pass
        
    confirm = input("\n👉 생성된 이미지들을 확인하셨나요? 이대로 고품질 비디오 렌더링을 진행할까요? (Y/N): ").strip().upper()
    if confirm != 'Y':
        print("🛑 사용자가 렌더링을 취소했습니다. 스크립트를 종료합니다.")
        sys.exit(0)
        
    # 6. 비디오 렌더링
    print("\n🚀 FAI.AI Luma Dream Machine 병렬 비디오 생성 시작 (약 1~2분 소요)...")
    start_time = time.time()
    
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as executor:
        futures_v = {executor.submit(convert_to_video, results_images[i], i): i for i in range(8)}
        results_videos = [None] * 8
        for future in concurrent.futures.as_completed(futures_v):
            idx = futures_v[future]
            try:
                vid_path = future.result()
                results_videos[idx] = vid_path
            except Exception as e:
                print(f"❌ [{idx+1}/8] 비디오 렌더링 실패: {e}")
                
    valid_clips = [v for v in results_videos if v is not None]
    
    if len(valid_clips) < 5:
         print("❌ 절반 이상의 비디오 렌더링이 실패했습니다. 크레딧을 점검하거나 나중에 다시 시도하세요.")
         sys.exit(1)
         
    # 7. 씬 편집
    print("\n🔗 8개 씬 교차편집 및 영상 인코딩...")
    concat_list = os.path.join(TEMP_DIR, "concat_list.txt")
    with open(concat_list, "w", encoding="utf-8") as f:
        for clip in valid_clips:
            f.write(f"file '{clip.replace('\\', '/')}'\n")
            
    merged_video = os.path.join(TEMP_DIR, "merged_visuals.mp4")
    run_cmd(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", concat_list, "-c", "copy", merged_video])
    
    # 8. 최종 믹싱 (자막 & 오디오)
    output_path = os.path.join(os.path.expanduser("~"), "Desktop", "영상만들기", "Premium_Dynamic_Mode3.mp4")
    shutil.copy(sub_srt, "sub.srt")
    
    # 자막 필터 최적화: 가독성을 위한 Shadow=2 및 뒷배경(BackColour=&H80000000) 옵션 적용
    sub_filter = "[0:v]subtitles='sub.srt':force_style='Fontname=Malgun Gothic,FontSize=14,Alignment=2,MarginV=50,PrimaryColour=&H00FFFF,BorderStyle=1,Outline=1.5,Shadow=1.5,BackColour=&H80000000'[v_out]"
    
    cmd_final = []
    print("🎬 자막 및 사운드 최종 믹스 마스터링 진행 중...")
    
    if bgm_choice == "3" and ai_bgm_path:
        # AI 생성 BGM 믹싱 (BGM 음량 20%로 조절)
        filter_complex = (
            "[1:a]volume=1.5[aout_voice];"
            "[2:a]volume=0.2[aout_bgm];"
            "[aout_voice][aout_bgm]amix=inputs=2:duration=first:dropout_transition=2[aout];" + sub_filter
        )
        cmd_final = [
            "ffmpeg", "-y",
            "-i", merged_video,
            "-i", audio_wav,
            "-i", ai_bgm_path,
            "-filter_complex", filter_complex,
            "-map", "[v_out]", "-map", "[aout]",
            "-c:v", "libx264", "-preset", "fast", "-crf", "23",
            "-c:a", "aac", "-b:a", "192k",
            "-shortest", output_path
        ]
    elif bgm_choice == "2":
        # White Noise (Pink Noise 방식)
        filter_complex = (
            "[1:a]volume=1.5[a1];"
            "[2:a]volume=0.15[a2];"
            "[a1][a2]amix=inputs=2:duration=first:dropout_transition=2[aout];" + sub_filter
        )
        cmd_final = [
            "ffmpeg", "-y",
            "-i", merged_video,
            "-i", audio_wav,
            "-f", "lavfi", "-i", "anoisesrc=c=pink:r=44100:a=0.03",
            "-filter_complex", filter_complex,
            "-map", "[v_out]", "-map", "[aout]",
            "-c:v", "libx264", "-preset", "fast", "-crf", "23",
            "-c:a", "aac", "-b:a", "192k",
            "-shortest", output_path
        ]
    else:
        # BGM 없음
        filter_complex = "[1:a]volume=1.5[aout];" + sub_filter
        cmd_final = [
            "ffmpeg", "-y",
            "-i", merged_video,
            "-i", audio_wav,
            "-filter_complex", filter_complex,
            "-map", "[v_out]", "-map", "[aout]",
            "-c:v", "libx264", "-preset", "fast", "-crf", "23",
            "-c:a", "aac", "-b:a", "192k",
            "-shortest", output_path
        ]
        
    run_cmd(cmd_final)
    
    elapsed = time.time() - start_time
    print(f"\n🎉 [FAI.AI 프로덕션] 프리미엄 쇼츠 생성이 완료되었습니다! (비디오 렌더링 소요 시간: {elapsed:.1f}초)")
    print(f"📁 확인경로: {output_path}")
    
    print("-" * 50)
    clean_choice = input("🗑️ 렌더링에 사용된 40MB 가량의 원본 썸네일/비디오 생성 파일들을 깨끗하게 정리하시겠습니까? (Y/N): ").strip().upper()
    if clean_choice == 'Y':
        shutil.rmtree(TEMP_DIR, ignore_errors=True)
        # 삭제 후 오류 방지를 위해 폴더만 다시 생성
        os.makedirs(TEMP_DIR, exist_ok=True)
        print("✅ 임시 파일 정리가 완료되었습니다.")

if __name__ == "__main__":
    main()

import urllib.request
import os

url = "https://github.com/intel-iot-devkit/sample-videos/raw/master/people-detection.mp4"
# Save next to main.py, which loads the video from its own folder
output_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sample_video.mp4")

print(f"Downloading {url} to {output_path}...")
try:
    urllib.request.urlretrieve(url, output_path)
    print("Download complete.")
except Exception as e:
    print(f"Error downloading video: {e}")

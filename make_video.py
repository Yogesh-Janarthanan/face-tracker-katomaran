import cv2
import numpy as np

print("Creating test video with simulated face...")

width, height = 640, 480
fps = 20
duration = 15  # 15 seconds

fourcc = cv2.VideoWriter_fourcc(*'mp4v')
out = cv2.VideoWriter('video.mp4', fourcc, fps, (width, height))

for i in range(fps * duration):
    # Gray background
    frame = np.ones((height, width, 3), dtype=np.uint8) * 180
    
    # Simulate face (oval shape)
    center_x = 200 + int((i / (fps * duration)) * 240)
    center_y = 240
    
    # Face
    cv2.ellipse(frame, (center_x, center_y), (60, 80), 0, 0, 360, (220, 180, 160), -1)
    
    # Eyes
    cv2.circle(frame, (center_x - 20, center_y - 20), 8, (50, 50, 50), -1)
    cv2.circle(frame, (center_x + 20, center_y - 20), 8, (50, 50, 50), -1)
    
    # Mouth
    cv2.ellipse(frame, (center_x, center_y + 20), (20, 10), 0, 0, 180, (100, 50, 50), 2)
    
    out.write(frame)

out.release()
print("✓ Created video.mp4")
import cv2
import numpy as np

# Open webcam
cap = cv2.VideoCapture(0)

# Define codec and create VideoWriter
fourcc = cv2.VideoWriter_fourcc(*'mp4v')
out = cv2.VideoWriter('video.mp4', fourcc, 20.0, (640, 480))

print("Recording... Press 'q' to stop")

while True:
    ret, frame = cap.read()
    if not ret:
        break
    
    # Write frame
    out.write(frame)
    
    # Display
    cv2.imshow('Recording - Press Q to stop', frame)
    
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# Release
cap.release()
out.release()
cv2.destroyAllWindows()

print("Video saved as video.mp4")
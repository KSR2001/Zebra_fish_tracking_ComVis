import os
import cv2
import math
import numpy as np
from fastapi import HTTPException
from api.baseManager import BaseMamager
from scipy.spatial.distance import mahalanobis

class Preprocessing(BaseMamager):
    def __init__(self, directory_path: str, output_path: str):
        self.directory_path = directory_path
        self.output_path = output_path

    async def getVideoPaths(self):
        if not os.path.isdir(self.directory_path):
            raise HTTPException(status_code=400, detail="Invalid directory path")

        video_paths = [
            os.path.join(self.directory_path, f)
            for f in os.listdir(self.directory_path)
            if f.endswith(('.mp4', '.avi', '.mov'))
        ]

        if not video_paths:
            raise HTTPException(status_code=404, detail="No video files found")

        return video_paths

    async def addFilters(self, video_paths, filter_name: str):
        return video_paths

    async def backgroundSubtraction(self, video_path):
        cap = cv2.VideoCapture(video_path)
        backSub = cv2.createBackgroundSubtractorKNN(detectShadows=True)
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (1, 1))

        output_filename = os.path.join(self.output_path, f"processed_{os.path.basename(video_path)}")
        bg_subtracted_filename = os.path.join(self.output_path, f"bg_subtracted_{os.path.basename(video_path)}")

        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        frame_width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        frame_height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        fps = cap.get(cv2.CAP_PROP_FPS)
        out = cv2.VideoWriter(output_filename, fourcc, fps, (frame_width, frame_height))
        out_bg_subtracted = cv2.VideoWriter(bg_subtracted_filename, fourcc, fps, (frame_width, frame_height), isColor=False)

        while True:
            ret, frame = cap.read()
            if not ret:
                break

            fgMask = backSub.apply(frame)
            fgMask = cv2.morphologyEx(fgMask, cv2.MORPH_OPEN, kernel, iterations=4)

            contours, _ = cv2.findContours(fgMask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            contours = sorted(contours, key=cv2.contourArea, reverse=True)

            bounding_boxes = []

            for contour in contours[:6]:
                area = cv2.contourArea(contour)
                if area > 140:
                    x, y, w, h = cv2.boundingRect(contour)
                    roi = fgMask[y:y + h, x:x + w]

                    roi_frame = frame[y:y + h, x:x + w]
                    roi_gray = cv2.cvtColor(roi_frame, cv2.COLOR_BGR2GRAY)
                    brightness = np.mean(roi_gray)
                    contrast = np.std(roi_gray)

                    bounding_boxes.append({
                        'x': x,
                        'y': y,
                        'w': w,
                        'h': h,
                        'area': area,
                        'brightness': brightness,
                        'contrast': contrast
                    })

                    #v2.rectangle(frame, (x, y), (x + w, y + h), (0, 0, 255), 2)
                    #cv2.putText(frame, f"Brightness: {brightness:.2f}", (x, y + h + 10),
                                #cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
                    #cv2.putText(frame, f"Contrast: {contrast:.2f}", (x, y + h + 30),
                                #cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)

            bounding_boxes = await self.match_bounding_boxes(bounding_boxes)
            for i in range(min(5, len(bounding_boxes))):
                box = bounding_boxes[i]
                x, y, w, h = box['x'], box['y'], box['w'], box['h']
                cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)

            out.write(frame)
            out_bg_subtracted.write(fgMask)

        cap.release()
        out.release()
        out_bg_subtracted.release()

        return {
            "processed_video": output_filename,
            "bg_subtracted_video": bg_subtracted_filename
        }

    async def match_bounding_boxes(self, bounding_boxes):
        if len(bounding_boxes) <= 1:
            return bounding_boxes

        features = np.array([
            [box['area'], box['contrast'], box['brightness']]
            for box in bounding_boxes
        ])

        filtered_boxes = [box for i, box in enumerate(bounding_boxes) if features[i][0] >= 500]
        if not filtered_boxes:
            return []

        filtered_features = np.array([
            [ box['contrast'], box['brightness']]
            for box in filtered_boxes
        ])

        z_features = (filtered_features - filtered_features.mean(axis=0)) / filtered_features.std(axis=0)

        inv_cov_matrix = np.linalg.inv(np.cov(z_features.T))
        mean_vector = z_features.mean(axis=0)

        distances = [
            mahalanobis(row, mean_vector, inv_cov_matrix)
            for row in z_features
        ]

        for i, box in enumerate(filtered_boxes):
            box['score'] = -distances[i]  

        final_boxes = [box for box in filtered_boxes if box['area'] > 1600]

        remaining_boxes = [box for box in filtered_boxes if box['area'] <= 1600]
        remaining_boxes.sort(key=lambda x: x['score'], reverse=True)

        final_boxes.extend(remaining_boxes)

        return final_boxes


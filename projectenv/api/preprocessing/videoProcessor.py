import os
from fastapi import HTTPException
from api.baseManager import BaseMamager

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

        print(video_paths)
        
    async def addFilters(self, video_paths, filter_name: str):
        pass

    async def backgroundSubtraction(self, filtered_video):
        pass 
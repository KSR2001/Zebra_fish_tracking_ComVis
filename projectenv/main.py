from fastapi import FastAPI, Depends
from fastapi import FastAPI, HTTPException
from api.preprocessing.videoProcessor import Preprocessing

app = FastAPI(
        title="Fish Tracking API", 
        description="Tracking Zebrafish in Laboratory Conditions",
        version="1.0.0"
    )

@app.post("/get_video_path_for_preprocess")
async def get_video_path_for_preprocess(directory_path: str, output_path: str):
    try:
        preprocessing = Preprocessing(directory_path=directory_path, output_path=output_path)
        
        video_paths = await preprocessing.getVideoPaths()
        
        filtered_video_paths = await preprocessing.addFilters(video_paths, filter_name='no filter')

        processed_video_paths = []
        background_sub_video_paths = []
        
        for video_path in filtered_video_paths:
            result = await preprocessing.backgroundSubtraction(video_path)
            
            processed_video_paths.append(result['processed_video'])
            background_sub_video_paths.append(result['bg_subtracted_video'])

        return {
            "processed_videos": processed_video_paths,
            "background_sub_videos": background_sub_video_paths
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"An error occurred: {str(e)}")

@app.post("/get_detectFish")
async def detectFishByAlgorithems(detectFIsh):
    #preprocessing = Preprocessing(directory_path=directory_path, output_path=output_path)
    pass
 


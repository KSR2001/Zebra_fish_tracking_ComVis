from fastapi import FastAPI, Depends
from fastapi import FastAPI, HTTPException
from api.preprocessing.videoProcessor import Preprocessing

app = FastAPI(
        title="Fish Tracking API", 
        description="Tracking Zebrafish in Laboratory Conditions",
        version="1.0.0"
    )

@app.post("/get_video_path_for_preprocess")
async def getVideoPathForPreprocess(directory_path: str, output_path: str, filter_name: str):
    try:
        #sequensial process
        preprocessing = Preprocessing(directory_path=directory_path, output_path=output_path)
        preproced_video = await preprocessing.getVideoPaths()
        filtered_video = await preprocessing.addFilters(preproced_video, filter_name)
        background_subtracted_video  = await preprocessing.backgroundSubtraction(filtered_video)
        #if you want to more  processing, you can add more methods here

        return {
            "background_subtracted_videos": background_subtracted_video
        }
    # use error handling properway
    except HTTPException as e:
        return {"error": str(e.detail)}  

@app.post("/get_detectFish")
async def detectFishByAlgorithems(detectFIsh):
    #preprocessing = Preprocessing(directory_path=directory_path, output_path=output_path)
    pass
 


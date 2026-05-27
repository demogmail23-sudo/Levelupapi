# api.py - Render.com ke liye optimized
from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
import asyncio
import os
import json
import time
from datetime import datetime

app = FastAPI(title="FreeFire Auto Level Up Bot API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class AutoStartRequest(BaseModel):
    team_code: str
    duration: Optional[int] = 18
    wait_after_match: Optional[int] = 5
    delay: Optional[float] = 0.1

class SendMessageRequest(BaseModel):
    target_uid: str
    message: str
    chat_type: Optional[int] = 1

bot_state = {
    "status": "offline",
    "bot_uid": None,
    "region": None,
    "auto_start_active": False,
    "start_time": None
}

whisper_writer = None
online_writer = None
auto_start_running = False
stop_auto = False

def get_bot_credentials():
    """Environment variables se credentials read karega"""
    uid = os.environ.get("BOT_UID")
    password = os.environ.get("BOT_PASSWORD")
    
    if not uid or not password:
        return None, None, "BOT_UID or BOT_PASSWORD not set in environment"
    
    return uid, password, None

async def initialize_bot():
    global bot_state, whisper_writer, online_writer
    
    uid, password, error = get_bot_credentials()
    if error:
        return None, error
    
    print(f"📱 Logging in with UID: {uid}")
    
    try:
        from autoup import AuToUpDaTE
        from xDL import Uaa
        from Pb2 import MajoRLoGinrEs_pb2, PorTs_pb2, MajoRLoGinrEq_pb2
        import aiohttp
        from Crypto.Cipher import AES
        from Crypto.Util.Padding import pad
        import ssl
        
        login_url, ob, version = AuToUpDaTE()
        
        # Get access token
        url = "https://100067.connect.garena.com/oauth/guest/token/grant"
        headers = {
            "User-Agent": await Uaa(),
            "Content-Type": "application/x-www-form-urlencoded"
        }
        data = {
            "uid": uid,
            "password": password,
            "response_type": "token",
            "client_type": "2",
            "client_secret": "2ee44819e9b4598845141067b281621874d0d5d7af9d8f7e00c1e54715b7d1e3",
            "client_id": "100067"
        }
        
        async with aiohttp.ClientSession() as session:
            async with session.post(url, headers=headers, data=data) as response:
                if response.status != 200:
                    return None, f"Login failed: Status {response.status}"
                resp_data = await response.json()
                open_id = resp_data.get("open_id")
                access_token = resp_data.get("access_token")
                
                if not open_id:
                    return None, "Failed to get open_id/access_token"
        
        # MajorLogin
        major_login = MajoRLoGinrEq_pb2.MajorLogin()
        major_login.event_time = str(datetime.now())[:-7]
        major_login.game_name = "free fire"
        major_login.platform_id = 1
        major_login.client_version = version
        major_login.system_software = "Android OS 9 / API-28"
        major_login.system_hardware = "Handheld"
        major_login.telecom_operator = "Verizon"
        major_login.network_type = "WIFI"
        major_login.screen_width = 1920
        major_login.screen_height = 1080
        major_login.screen_dpi = "280"
        major_login.processor_details = "ARM64 FP ASIMD AES VMH | 2865 | 4"
        major_login.memory = 3003
        major_login.gpu_renderer = "Adreno (TM) 640"
        major_login.gpu_version = "OpenGL ES 3.1 v1.46"
        major_login.unique_device_id = "Google|34a7dcdf-a7d5-4cb6-8d7e-3b0e448a0c57"
        major_login.client_ip = "223.191.51.89"
        major_login.language = "en"
        major_login.open_id = open_id
        major_login.open_id_type = "4"
        major_login.device_type = "Handheld"
        major_login.memory_available.version = 55
        major_login.memory_available.hidden_value = 81
        major_login.access_token = access_token
        major_login.platform_sdk_id = 1
        major_login.client_using_version = "7428b253defc164018c604a1ebbfebdf"
        major_login.login_by = 3
        major_login.channel_type = 3
        major_login.cpu_type = 2
        major_login.cpu_architecture = "64"
        major_login.login_open_id_type = 4
        major_login.analytics_detail = b"FwQVTgUPX1UaUllDDwcWCRBpWAUOUgsvA1snWlBaO1kFYg=="
        major_login.release_channel = "android"
        major_login.origin_platform_type = "4"
        major_login.primary_platform_type = "4"
        
        # Encrypt
        key = b'Yg&tc%DEuh6%Zc^8'
        iv = b'6oyZDr22E3ychjM%'
        cipher = AES.new(key, AES.MODE_CBC, iv)
        padded = pad(major_login.SerializeToString(), AES.block_size)
        encrypted_payload = cipher.encrypt(padded)
        
        hr = {
            'User-Agent': Uaa(),
            'Connection': "Keep-Alive",
            'Content-Type': "application/x-www-form-urlencoded",
            'X-Unity-Version': "2018.4.11f1",
            'ReleaseVersion': ob
        }
        
        ssl_context = ssl.create_default_context()
        ssl_context.check_hostname = False
        ssl_context.verify_mode = ssl.CERT_NONE
        
        async with aiohttp.ClientSession() as session:
            async with session.post(f"{login_url}MajorLogin", data=encrypted_payload, headers=hr, ssl=ssl_context) as response:
                if response.status != 200:
                    return None, "MajorLogin failed"
                login_data = await response.read()
        
        auth = MajoRLoGinrEs_pb2.MajorLoginRes()
        auth.ParseFromString(login_data)
        
        bot_state["bot_uid"] = str(auth.account_uid)
        bot_state["region"] = getattr(auth, 'region', 'IND')
        bot_state["status"] = "online"
        bot_state["start_time"] = datetime.now().isoformat()
        
        return {
            "success": True,
            "bot_uid": str(auth.account_uid),
            "region": bot_state["region"],
            "message": f"Logged in with UID: {uid}"
        }, None
        
    except Exception as e:
        return None, str(e)

@app.get("/")
async def root():
    return {
        "name": "FreeFire Auto Level Up Bot API",
        "version": "1.0.0",
        "developer": "DevilH3x",
        "status": "active",
        "bot_status": bot_state["status"]
    }

@app.get("/status")
async def get_status():
    return {
        "bot_uid": bot_state["bot_uid"],
        "region": bot_state["region"],
        "status": bot_state["status"],
        "auto_start_active": bot_state["auto_start_active"],
        "start_time": bot_state["start_time"]
    }

@app.post("/login")
async def login_bot():
    if bot_state["status"] == "online":
        return {"success": True, "message": "Bot already online", "bot_uid": bot_state["bot_uid"]}
    
    result, error = await initialize_bot()
    if error:
        raise HTTPException(status_code=401, detail=f"Login failed: {error}")
    
    return result

@app.post("/auto-start")
async def start_auto_level_up(request: AutoStartRequest, background_tasks: BackgroundTasks):
    global auto_start_running, stop_auto
    
    if bot_state["status"] != "online":
        raise HTTPException(status_code=400, detail="Bot not online. Please call /login first")
    
    if auto_start_running:
        raise HTTPException(status_code=400, detail="Auto start already running")
    
    if not request.team_code.isdigit():
        raise HTTPException(status_code=400, detail="Team code must be numbers only")
    
    auto_start_running = True
    stop_auto = False
    bot_state["auto_start_active"] = True
    
    background_tasks.add_task(run_auto_loop, request.team_code)
    
    return {
        "success": True,
        "message": f"Auto level up started for team {request.team_code}",
        "team_code": request.team_code
    }

async def run_auto_loop(team_code: str):
    global auto_start_running, stop_auto
    from xDL import GeneRaTePk, CrEaTe_ProTo
    
    try:
        while not stop_auto:
            print(f"Joining team {team_code}...")
            await asyncio.sleep(5)
            
            if stop_auto:
                break
            
            print("Waiting for match to end...")
            await asyncio.sleep(20)
            
            if stop_auto:
                break
            
            print("Leaving squad...")
            await asyncio.sleep(2)
    except Exception as e:
        print(f"Auto loop error: {e}")
    finally:
        auto_start_running = False
        bot_state["auto_start_active"] = False

@app.post("/stop")
async def stop_auto_level_up():
    global stop_auto, auto_start_running
    if not auto_start_running:
        raise HTTPException(status_code=400, detail="No auto start running")
    stop_auto = True
    auto_start_running = False
    bot_state["auto_start_active"] = False
    return {"success": True, "message": "Auto level up stopped"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=10000)

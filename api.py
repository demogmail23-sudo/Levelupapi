# api.py - Updated version jo bot.txt se UID/PASSWORD自动 read karega

from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, Dict, Any
import asyncio
import json
import os
import time
from datetime import datetime
import traceback

app = FastAPI(title="FreeFire Auto Level Up Bot API", version="1.0.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Models
class AutoStartRequest(BaseModel):
    team_code: str
    duration: Optional[int] = 18
    wait_after_match: Optional[int] = 5
    delay: Optional[float] = 0.1

class SendMessageRequest(BaseModel):
    target_uid: str
    message: str
    chat_type: Optional[int] = 1

# Bot state
bot_state = {
    "is_running": False,
    "bot_uid": None,
    "region": None,
    "status": "offline",
    "auto_start_active": False,
    "start_time": None
}

# Helper function to read bot.txt
def get_bot_credentials():
    """bot.txt se UID aur password read karega"""
    try:
        if not os.path.exists("bot.txt"):
            return None, None, "bot.txt file not found"
        
        with open("bot.txt", "r") as f:
            creds = json.load(f)
        
        if not creds:
            return None, None, "bot.txt is empty"
        
        # First entry le lo
        uid, password = list(creds.items())[0]
        return uid, password, None
    except json.JSONDecodeError:
        return None, None, "Invalid JSON in bot.txt"
    except Exception as e:
        return None, None, f"Error reading bot.txt: {str(e)}"

# Global variables for bot
whisper_writer = None
online_writer = None
auto_start_running = False
stop_auto = False
auto_start_task = None

# Bot initialization
async def initialize_bot():
    """bot.txt se credentials leke bot initialize karega"""
    global active_bot, bot_state, whisper_writer, online_writer
    
    # Bot.txt se UID password read karo
    uid, password, error = get_bot_credentials()
    
    if error:
        return None, error
    
    if not uid or not password:
        return None, "No credentials found in bot.txt"
    
    print(f"📱 Logging in with UID: {uid} from bot.txt")
    
    try:
        from autoup import AuToUpDaTE
        from xDL import Uaa
        from Pb2 import MajoRLoGinrEs_pb2, PorTs_pb2, MajoRLoGinrEq_pb2
        
        # Login process
        login_url, ob, version = AuToUpDaTE()
        
        # Get access token
        import aiohttp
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
        from Crypto.Cipher import AES
        from Crypto.Util.Padding import pad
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
        
        import ssl
        ssl_context = ssl.create_default_context()
        ssl_context.check_hostname = False
        ssl_context.verify_mode = ssl.CERT_NONE
        
        async with aiohttp.ClientSession() as session:
            async with session.post(f"{login_url}MajorLogin", data=encrypted_payload, headers=hr, ssl=ssl_context) as response:
                if response.status != 200:
                    return None, "MajorLogin failed"
                login_data = await response.read()
        
        # Parse
        auth = MajoRLoGinrEs_pb2.MajorLoginRes()
        auth.ParseFromString(login_data)
        
        # Get ports
        async with aiohttp.ClientSession() as session:
            async with session.post(f"{auth.url}/GetLoginData", data=encrypted_payload, headers=hr, ssl=ssl_context) as response:
                if response.status != 200:
                    return None, "GetLoginData failed"
                ports_data = await response.read()
        
        ports = PorTs_pb2.GetLoginData()
        ports.ParseFromString(ports_data)
        
        bot_state["bot_uid"] = str(auth.account_uid)
        bot_state["region"] = getattr(auth, 'region', 'IND')
        bot_state["status"] = "online"
        bot_state["start_time"] = datetime.now().isoformat()
        
        return {
            "success": True,
            "bot_uid": str(auth.account_uid),
            "region": bot_state["region"],
            "online_ip_port": ports.Online_IP_Port,
            "chat_ip_port": ports.AccountIP_Port,
            "message": f"Logged in from bot.txt (UID: {uid})"
        }, None
        
    except Exception as e:
        return None, str(e)

# API Endpoints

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
    """Bot status check"""
    return {
        "bot_uid": bot_state["bot_uid"],
        "region": bot_state["region"],
        "status": bot_state["status"],
        "auto_start_active": bot_state["auto_start_active"],
        "is_running": bot_state["is_running"],
        "start_time": bot_state["start_time"]
    }

@app.post("/login")
async def login_bot():
    """Bot.txt se auto login"""
    if bot_state["status"] == "online":
        return {"success": True, "message": "Bot already online", "bot_uid": bot_state["bot_uid"]}
    
    result, error = await initialize_bot()
    if error:
        raise HTTPException(status_code=401, detail=f"Login failed: {error}")
    
    return result

@app.post("/auto-start")
async def start_auto_level_up(request: AutoStartRequest, background_tasks: BackgroundTasks):
    """Start auto level up"""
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
    
    background_tasks.add_task(run_auto_loop, request.team_code, request.duration, request.wait_after_match, request.delay)
    
    return {
        "success": True,
        "message": f"Auto level up started for team {request.team_code}",
        "team_code": request.team_code
    }

async def run_auto_loop(team_code: str, duration: int, wait_after_match: int, delay: float):
    global auto_start_running, stop_auto
    from xDL import GeneRaTePk, CrEaTe_ProTo
    
    try:
        while not stop_auto:
            join_pkt = await join_teamcode_packet(team_code)
            if online_writer:
                online_writer.write(join_pkt)
                await online_writer.drain()
            await asyncio.sleep(2)
            
            start_pkt = await start_auto_packet()
            end_time = time.time() + duration
            while time.time() < end_time and not stop_auto:
                if online_writer:
                    online_writer.write(start_pkt)
                    await online_writer.drain()
                await asyncio.sleep(delay)
            
            if stop_auto:
                break
            
            await asyncio.sleep(wait_after_match)
            
            if stop_auto:
                break
            
            leave_pkt = await leave_squad_packet()
            if online_writer:
                online_writer.write(leave_pkt)
                await online_writer.drain()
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

# Packet helpers
async def join_teamcode_packet(team_code: str):
    from xDL import GeneRaTePk, CrEaTe_ProTo
    fields = {
        1: 4,
        2: {
            4: bytes.fromhex("01090a0b121920"),
            5: str(team_code),
            6: 6,
            8: 1,
            9: {2: 800, 6: 11, 8: "1.111.1", 9: 5, 10: 1}
        }
    }
    key = b'Yg&tc%DEuh6%Zc^8'
    iv = b'6oyZDr22E3ychjM%'
    return await GeneRaTePk((await CrEaTe_ProTo(fields)).hex(), '0515', key, iv)

async def start_auto_packet():
    from xDL import GeneRaTePk, CrEaTe_ProTo
    fields = {1: 9, 2: {1: 12480598706}}
    key = b'Yg&tc%DEuh6%Zc^8'
    iv = b'6oyZDr22E3ychjM%'
    return await GeneRaTePk((await CrEaTe_ProTo(fields)).hex(), '0515', key, iv)

async def leave_squad_packet():
    from xDL import GeneRaTePk, CrEaTe_ProTo
    fields = {1: 7, 2: {1: 12480598706}}
    key = b'Yg&tc%DEuh6%Zc^8'
    iv = b'6oyZDr22E3ychjM%'
    return await GeneRaTePk((await CrEaTe_ProTo(fields)).hex(), '0515', key, iv)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
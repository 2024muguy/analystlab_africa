"""
CV Architect Pro - Streaming Routes
WebSocket and SSE endpoints with proper auth validation.
"""

from fastapi import APIRouter, WebSocket, WebSocketDisconnect, HTTPException, Query, Depends
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from typing import Optional, AsyncGenerator
import asyncio
import json
import logging
from datetime import datetime, timezone

from auth.jwt_handler import validate_access_token

logger = logging.getLogger(__name__)

router = APIRouter()


class StreamCoverLetterRequest(BaseModel):
    resume_text: str
    job_description: str
    tone: str = "Professional"


# ============================================================================
# WEBSOCKET AUTH HELPER
# ============================================================================

async def validate_websocket_token(
    websocket: WebSocket,
    token: Optional[str] = Query(None),
) -> Optional[dict]:
    """
    Validate JWT token from WebSocket query parameter.
    Returns user dict if valid, None if invalid.
    """
    if not token:
        await websocket.close(code=4001, reason="Missing token")
        return None
    
    payload = validate_access_token(token)
    if not payload:
        await websocket.close(code=4001, reason="Invalid or expired token")
        return None
    
    return {
        "user_id": payload.get("sub"),
        "email": payload.get("email"),
        "role": payload.get("role", "user"),
    }


# ============================================================================
# SSE STREAMING
# ============================================================================

async def generate_cover_letter_stream(
    resume_text: str,
    job_description: str,
    tone: str,
) -> AsyncGenerator[str, None]:
    """Stream cover letter via SSE."""
    from app import get_swarm
    swarm = get_swarm()
    
    yield f"data: {json.dumps({'event': 'start'})}\n\n"
    
    try:
        detected_agent, confidence, _ = swarm.detect_domain(job_description, resume_text)
        yield f"data: {json.dumps({'event': 'domain', 'agent': detected_agent, 'confidence': confidence})}\n\n"
        
        agent = swarm.agents.get(detected_agent, swarm.agents['GeneralResumeAgent'])
        prompt = agent.construct_prompt(
            f"Generate a {tone} cover letter.\n\nJob: {job_description}\n\nResume: {resume_text}"
        )
        
        from google import genai
        import os
        client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
        
        stream = client.interactions.create(model="gemini-3.6-flash", input=prompt, stream=True)
        
        for event in stream:
            if event.event_type == "step.delta" and event.delta:
                if getattr(event.delta, "type", None) == "text" and event.delta.text:
                    yield f"data: {json.dumps({'event': 'chunk', 'text': event.delta.text})}\n\n"
                    await asyncio.sleep(0.01)
        
        yield f"data: {json.dumps({'event': 'complete'})}\n\n"
    except Exception as e:
        yield f"data: {json.dumps({'event': 'error', 'message': str(e)})}\n\n"


@router.post("/cover-letter/stream")
async def stream_cover_letter(request: StreamCoverLetterRequest):
    """Stream cover letter via SSE (auth via Authorization header)."""
    return StreamingResponse(
        generate_cover_letter_stream(request.resume_text, request.job_description, request.tone),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


# ============================================================================
# WEBSOCKET ENDPOINTS
# ============================================================================

@router.websocket("/ws/cover-letter")
async def ws_cover_letter(websocket: WebSocket):
    """WebSocket for streaming cover letter (token in query param)."""
    # Validate token FIRST before accepting
    token = websocket.query_params.get("token")
    user = await validate_websocket_token(websocket, token)
    
    if not user:
        return  # Connection already closed by validate function
    
    # Now accept the connection
    await websocket.accept()
    logger.info(f"WebSocket connected: {user['email']}")
    
    try:
        data = await websocket.receive_json()
        
        resume_text = data.get("resume_text", "")
        job_description = data.get("job_description", "")
        tone = data.get("tone", "Professional")
        
        if len(resume_text) < 10 or len(job_description) < 10:
            await websocket.send_json({"event": "error", "message": "Text too short"})
            await websocket.close()
            return
        
        from app import get_swarm
        swarm = get_swarm()
        
        await websocket.send_json({"event": "start"})
        
        detected_agent, confidence, _ = swarm.detect_domain(job_description, resume_text)
        await websocket.send_json({"event": "domain", "agent": detected_agent})
        
        agent = swarm.agents.get(detected_agent, swarm.agents['GeneralResumeAgent'])
        prompt = agent.construct_prompt(
            f"Generate a {tone} cover letter.\n\nJob: {job_description}\n\nResume: {resume_text}"
        )
        
        from google import genai
        import os
        client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
        
        stream = client.interactions.create(model="gemini-3.6-flash", input=prompt, stream=True)
        
        for event in stream:
            if event.event_type == "step.delta" and event.delta:
                if getattr(event.delta, "type", None) == "text" and event.delta.text:
                    await websocket.send_json({"event": "chunk", "text": event.delta.text})
        
        await websocket.send_json({"event": "complete"})
        
    except WebSocketDisconnect:
        logger.info("WebSocket client disconnected")
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
        try:
            await websocket.send_json({"event": "error", "message": str(e)})
        except:
            pass
    finally:
        try:
            await websocket.close()
        except:
            pass


@router.websocket("/ws/resume-optimize")
async def ws_resume_optimize(websocket: WebSocket):
    """WebSocket for streaming resume optimization (token in query param)."""
    # Validate token FIRST
    token = websocket.query_params.get("token")
    user = await validate_websocket_token(websocket, token)
    
    if not user:
        return
    
    # Accept connection
    await websocket.accept()
    logger.info(f"Resume optimize WS connected: {user['email']}")
    
    try:
        data = await websocket.receive_json()
        
        resume_text = data.get("resume_text", "")
        job_description = data.get("job_description", "")
        template = data.get("template", "basic")
        
        from app import get_pipeline
        
        await websocket.send_json({"event": "stage", "progress": 10, "message": "Starting..."})
        
        pipeline = get_pipeline()
        
        stages = [
            (20, "Ingesting document..."),
            (35, "Extracting information..."),
            (50, "Classifying domain..."),
            (65, "Optimizing content..."),
            (80, "Scoring ATS compatibility..."),
            (90, "Formatting with template..."),
        ]
        
        for progress, message in stages:
            await websocket.send_json({"event": "stage", "progress": progress, "message": message})
            await asyncio.sleep(0.3)
        
        context = pipeline.process(
            resume_text=resume_text,
            job_description=job_description,
            template=template,
            auto_approve=True,
        )
        
        await websocket.send_json({
            "event": "complete",
            "optimized_resume": context.formatted_output or context.optimized_content,
            "ats_score": context.ats_score,
            "detected_domain": context.detected_domain,
            "suggestions": context.optimization_suggestions,
        })
        
    except WebSocketDisconnect:
        logger.info("WebSocket client disconnected")
    except Exception as e:
        logger.error(f"Resume optimize WS error: {e}")
        try:
            await websocket.send_json({"event": "error", "message": str(e)})
        except:
            pass
    finally:
        try:
            await websocket.close()
        except:
            pass


@router.websocket("/ws/skills-gap")
async def ws_skills_gap(websocket: WebSocket):
    """WebSocket for streaming skills gap analysis."""
    token = websocket.query_params.get("token")
    user = await validate_websocket_token(websocket, token)
    
    if not user:
        return
    
    await websocket.accept()
    
    try:
        data = await websocket.receive_json()
        resume_text = data.get("resume_text", "")
        job_description = data.get("job_description", "")
        
        from app import get_swarm
        swarm = get_swarm()
        
        await websocket.send_json({"event": "start"})
        
        result = swarm.analyze_skills_gap(
            resume_text=resume_text,
            job_description=job_description,
        )
        
        await websocket.send_json({
            "event": "complete",
            "content": result.content,
            "success": result.success,
        })
        
    except WebSocketDisconnect:
        pass
    except Exception as e:
        try:
            await websocket.send_json({"event": "error", "message": str(e)})
        except:
            pass
    finally:
        try:
            await websocket.close()
        except:
            pass
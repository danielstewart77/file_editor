from fastapi import Depends, FastAPI, HTTPException, Request, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import List, Optional
import os
import logging
import uvicorn
import shutil

import auth
from file_system import (
    list_directory_contents,
    read_file,
    create_file,
    make_directory,
    remove_file_or_directory,
    file_exists,
    is_allowed,
    ALLOWED_DIRS
)

# Setup logging
logging.basicConfig(level=logging.INFO, format="%(message)s")
log = logging.getLogger(__name__)

# Create the FastAPI app
app = FastAPI(title="File Editor API", version="1.0.0", docs_url=None, redoc_url=None, openapi_url=None)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://192.168.4.64:4200"],  # Angular dev server
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Pydantic models
class FileItem(BaseModel):
    name: str
    path: str
    isDirectory: bool

class SaveFileRequest(BaseModel):
    file_path: str
    content: str

class CreateFileRequest(BaseModel):
    file_path: str

class CreateDirectoryRequest(BaseModel):
    dir_path: str

class DeleteRequest(BaseModel):
    path: str
    recursive: bool = False

class ResponseMessage(BaseModel):
    message: str

class FileContentResponse(BaseModel):
    content: str

class FileExistsResponse(BaseModel):
    exists: bool

class LoginRequest(BaseModel):
    username: str
    password: str


@app.post("/login")
async def login(body: LoginRequest):
    """Called directly by the static login page (not the Angular app) — this
    process holds full read/write access to /home/daniel/, so every file
    route below requires a session before this endpoint existed."""
    try:
        result = auth.login(body.username, body.password)
    except auth.LoginFailed as exc:
        return JSONResponse({"detail": str(exc)}, status_code=401)
    response = JSONResponse({"ok": True})
    auth.set_session_cookie(response, result["token"])
    return response


@app.post("/logout")
async def logout(request: Request):
    token = request.cookies.get(auth.SESSION_COOKIE_NAME)
    auth.revoke(token)
    response = JSONResponse({"ok": True})
    auth.clear_session_cookie(response)
    return response


@app.get("/auth/verify")
async def auth_verify(user: dict = Depends(auth.require_auth)):
    """nginx auth_request target — status code is all that matters here."""
    del user
    return {"ok": True}


@app.get("/api/files/list", response_model=List[FileItem])
async def list_files(path: str = "", user: dict = Depends(auth.require_auth)):
    """List files and directories in the specified path."""
    del user
    try:
        if not path:
            path = ALLOWED_DIRS[0]
        
        abs_path = os.path.abspath(path)
        if not is_allowed(abs_path):
            raise HTTPException(status_code=403, detail="Access denied")
        
        if not os.path.exists(abs_path):
            raise HTTPException(status_code=404, detail="Directory not found")
        
        if not os.path.isdir(abs_path):
            raise HTTPException(status_code=400, detail="Path is not a directory")
        
        items = []
        try:
            for item_name in os.listdir(abs_path):
                item_path = os.path.join(abs_path, item_name)
                is_dir = os.path.isdir(item_path)
                items.append(FileItem(
                    name=item_name,
                    path=item_path,
                    isDirectory=is_dir
                ))
        except PermissionError:
            raise HTTPException(status_code=403, detail="Permission denied")
        
        # Sort directories first, then files
        items.sort(key=lambda x: (not x.isDirectory, x.name.lower()))
        return items
        
    except HTTPException:
        raise
    except Exception as e:
        log.error(f"Error listing files: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/files/read", response_model=FileContentResponse)
async def read_file_endpoint(file_path: str, user: dict = Depends(auth.require_auth)):
    """Read the content of a file."""
    del user
    try:
        content = read_file(file_path)
        return FileContentResponse(content=content)
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="File not found")
    except ValueError as e:
        raise HTTPException(status_code=403, detail=str(e))
    except Exception as e:
        log.error(f"Error reading file: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/files/save", response_model=ResponseMessage)
async def save_file_endpoint(request: SaveFileRequest, user: dict = Depends(auth.require_auth)):
    """Save content to a file."""
    del user
    try:
        abs_path = os.path.abspath(request.file_path)
        if not is_allowed(abs_path):
            raise HTTPException(status_code=403, detail="Access denied")
        
        # Create directory if it doesn't exist
        os.makedirs(os.path.dirname(abs_path), exist_ok=True)
        
        with open(abs_path, 'w', encoding='utf-8') as f:
            f.write(request.content)
        
        return ResponseMessage(message="File saved successfully")
        
    except Exception as e:
        log.error(f"Error saving file: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/files/create", response_model=ResponseMessage)
async def create_file_endpoint(request: CreateFileRequest, user: dict = Depends(auth.require_auth)):
    """Create a new empty file."""
    del user
    try:
        result = create_file(request.file_path)
        return ResponseMessage(message=result)
    except ValueError as e:
        raise HTTPException(status_code=403, detail=str(e))
    except Exception as e:
        log.error(f"Error creating file: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/files/mkdir", response_model=ResponseMessage)
async def create_directory_endpoint(request: CreateDirectoryRequest, user: dict = Depends(auth.require_auth)):
    """Create a new directory."""
    del user
    try:
        log.info(f"Creating directory: {request.dir_path}")
        result = make_directory(request.dir_path)
        log.info(f"Directory created successfully: {result}")
        return ResponseMessage(message=result)
    except ValueError as e:
        log.error(f"Access denied for directory creation: {request.dir_path} - {str(e)}")
        raise HTTPException(status_code=403, detail=str(e))
    except Exception as e:
        log.error(f"Error creating directory: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/api/files/delete", response_model=ResponseMessage)
async def delete_item_endpoint(request: DeleteRequest, user: dict = Depends(auth.require_auth)):
    """Delete a file or directory."""
    del user
    try:
        result = remove_file_or_directory(request.path, request.recursive)
        return ResponseMessage(message=result)
    except ValueError as e:
        raise HTTPException(status_code=403, detail=str(e))
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="File or directory not found")
    except Exception as e:
        log.error(f"Error deleting item: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/files/exists", response_model=FileExistsResponse)
async def check_file_exists(file_path: str, user: dict = Depends(auth.require_auth)):
    """Check if a file or directory exists."""
    del user
    try:
        exists = file_exists(file_path)
        return FileExistsResponse(exists=exists)
    except ValueError as e:
        raise HTTPException(status_code=403, detail=str(e))
    except Exception as e:
        log.error(f"Error checking file existence: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}

@app.post("/api/files/upload", response_model=ResponseMessage)
async def upload_file(
    file: UploadFile = File(...),
    directory_path: str = Form(""),
    user: dict = Depends(auth.require_auth),
):
    """Upload a file to the specified directory."""
    del user
    try:
        # Use current directory if no path specified
        if not directory_path:
            directory_path = ALLOWED_DIRS[0]
        
        abs_dir_path = os.path.abspath(directory_path)
        if not is_allowed(abs_dir_path):
            raise HTTPException(status_code=403, detail="Access denied")
        
        # Create directory if it doesn't exist
        os.makedirs(abs_dir_path, exist_ok=True)
        
        # Create the full file path
        file_path = os.path.join(abs_dir_path, file.filename)
        
        # Check if file already exists
        if os.path.exists(file_path):
            # Add a number suffix to avoid overwriting
            base_name, ext = os.path.splitext(file.filename)
            counter = 1
            while os.path.exists(file_path):
                new_filename = f"{base_name}_{counter}{ext}"
                file_path = os.path.join(abs_dir_path, new_filename)
                counter += 1
        
        # Save the uploaded file
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        return ResponseMessage(message=f"File uploaded successfully: {os.path.basename(file_path)}")
        
    except Exception as e:
        log.error(f"Error uploading file: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        file.file.close()

if __name__ == "__main__":
    log.info("Starting FastAPI server on http://192.168.4.64:7779")
    uvicorn.run("api_server:app", host="0.0.0.0", port=7779, reload=True)

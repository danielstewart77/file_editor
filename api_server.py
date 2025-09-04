from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import os
import logging
import uvicorn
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
app = FastAPI(title="File Editor API", version="1.0.0")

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

@app.get("/api/files/list", response_model=List[FileItem])
async def list_files(path: str = ""):
    """List files and directories in the specified path."""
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
async def read_file_endpoint(file_path: str):
    """Read the content of a file."""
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
async def save_file_endpoint(request: SaveFileRequest):
    """Save content to a file."""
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
async def create_file_endpoint(request: CreateFileRequest):
    """Create a new empty file."""
    try:
        result = create_file(request.file_path)
        return ResponseMessage(message=result)
    except ValueError as e:
        raise HTTPException(status_code=403, detail=str(e))
    except Exception as e:
        log.error(f"Error creating file: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/files/mkdir", response_model=ResponseMessage)
async def create_directory_endpoint(request: CreateDirectoryRequest):
    """Create a new directory."""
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
async def delete_item_endpoint(request: DeleteRequest):
    """Delete a file or directory."""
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
async def check_file_exists(file_path: str):
    """Check if a file or directory exists."""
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

if __name__ == "__main__":
    log.info("Starting FastAPI server on http://192.168.4.64:7779")
    uvicorn.run("api_server:app", host="0.0.0.0", port=7779, reload=True)

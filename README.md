# File Editor Application

A modern web-based file editor built with Angular frontend and FastAPI backend.

## Features

- **File Browser**: Navigate through directories and select files
- **File Editor**: Edit text files with syntax highlighting
- **Real-time Sync**: Changes are synchronized between components
- **Security**: File access is restricted to allowed directories
- **REST API**: Full RESTful API for file operations

## Architecture

### Frontend (Angular)
- **File Picker Component**: Browse and select files from the file system
- **File Editor Component**: Edit file contents with save/reset functionality
- **File Service**: Manages state and API communication between components

### Backend (FastAPI)
- **RESTful API**: Provides endpoints for file operations
- **Security**: Path validation and access control
- **CORS Support**: Configured for Angular development server

## Project Structure

```
file_editor/
├── file-editor-frontend/          # Angular application
│   ├── src/
│   │   ├── app/
│   │   │   ├── components/
│   │   │   │   ├── file-picker/   # File browser component
│   │   │   │   └── file-editor/   # Text editor component
│   │   │   ├── services/
│   │   │   │   └── file.service.ts # API service
│   │   │   ├── app.component.*    # Main app component
│   │   │   └── ...
│   │   └── environments/          # Environment configs
│   └── ...
├── api_server.py                  # FastAPI backend server
├── file_system.py                 # File system operations
├── requirements.txt               # Python dependencies
├── start_app.sh                   # Startup script
└── README.md                      # This file
```

## API Endpoints

- `GET /api/files/list?path={path}` - List directory contents
- `GET /api/files/read?file_path={path}` - Read file content
- `POST /api/files/save` - Save file content
- `POST /api/files/create` - Create new file
- `POST /api/files/mkdir` - Create directory
- `DELETE /api/files/delete` - Delete file/directory
- `GET /api/files/exists?file_path={path}` - Check if file exists

## Setup and Installation

### Prerequisites
- Python 3.8+
- Node.js 18+
- npm

### Quick Start

1. **Clone and navigate to the project:**
   ```bash
   cd /home/daniel/Storage/Dev/file_editor
   ```

2. **Run the startup script:**
   ```bash
   ./start_app.sh
   ```

3. **Access the application:**
   - Web Interface: http://0.0.0.0:4200
   - API Documentation: http://0.0.0.0:7779/docs

### Manual Setup

1. **Install Python dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Install Angular dependencies:**
   ```bash
   cd file-editor-frontend
   npm install
   ```

3. **Start the FastAPI server:**
   ```bash
   cd ..
   python api_server.py
   ```

4. **Start the Angular dev server:**
   ```bash
   cd file-editor-frontend
   ng serve
   ```

## Security

The application implements several security measures:

- **Path Validation**: All file operations are restricted to allowed directories
- **Access Control**: Prevents directory traversal attacks
- **CORS Configuration**: Restricts API access to authorized origins

Currently allowed directories:
- `/home/daniel/Storage/Dev`

## Development

### Adding New Features

1. **Frontend Changes**: Modify Angular components in `file-editor-frontend/src/app/`
2. **Backend Changes**: Update FastAPI endpoints in `api_server.py`
3. **File Operations**: Extend functionality in `file_system.py`

### Testing

- **Backend**: FastAPI provides automatic API documentation at `/docs`
- **Frontend**: Angular dev server provides hot reload for development

## Legacy Files (Removed)

The following files were part of the old implementation and have been removed:
- `fastapi_server.py` (replaced by `api_server.py`)
- `file_editor.py` (functionality moved to Angular)
- `state.py` (state management moved to Angular service)

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## License

This project is open source. Please ensure compliance with any applicable licenses.

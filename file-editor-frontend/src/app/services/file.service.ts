import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { BehaviorSubject, Observable } from 'rxjs';
import { environment } from '../../environments/environment';

export interface FileItem {
  name: string;
  path: string;
  isDirectory: boolean;
}

export interface SaveResponse {
  message: string;
}

@Injectable({
  providedIn: 'root'
})
export class FileService {
  // Empty string is a valid, deliberate value (same-origin in production) —
  // only fall back when the key is genuinely absent from the environment.
  private readonly apiUrl = environment.apiUrl ?? 'http://192.168.4.64:7779';
  
  // State management for selected file
  private selectedFileSubject = new BehaviorSubject<string | null>(null);
  public selectedFile$ = this.selectedFileSubject.asObservable();

  // State management for file content
  private fileContentSubject = new BehaviorSubject<string>('');
  public fileContent$ = this.fileContentSubject.asObservable();

  constructor(private http: HttpClient) {}

  /**
   * Set the currently selected file path
   */
  setSelectedFile(filePath: string): void {
    this.selectedFileSubject.next(filePath);
  }

  /**
   * Get the currently selected file path
   */
  getSelectedFile(): string | null {
    return this.selectedFileSubject.value;
  }

  /**
   * Set file content in state
   */
  setFileContent(content: string): void {
    this.fileContentSubject.next(content);
  }

  /**
   * Get file content from state
   */
  getFileContent(): string {
    return this.fileContentSubject.value;
  }

  /**
   * List directory contents
   */
  listDirectory(path: string = ''): Observable<FileItem[]> {
    return this.http.get<FileItem[]>(`${this.apiUrl}/api/files/list`, {
      params: { path }
    });
  }

  /**
   * Read file content
   */
  readFile(filePath: string): Observable<{ content: string }> {
    return this.http.get<{ content: string }>(`${this.apiUrl}/api/files/read`, {
      params: { file_path: filePath }
    });
  }

  /**
   * Save file content
   */
  saveFile(filePath: string, content: string): Observable<SaveResponse> {
    return this.http.post<SaveResponse>(`${this.apiUrl}/api/files/save`, {
      file_path: filePath,
      content: content
    });
  }

  /**
   * Check if file exists
   */
  fileExists(filePath: string): Observable<{ exists: boolean }> {
    return this.http.get<{ exists: boolean }>(`${this.apiUrl}/api/files/exists`, {
      params: { file_path: filePath }
    });
  }

  /**
   * Create new file
   */
  createFile(filePath: string): Observable<{ message: string }> {
    return this.http.post<{ message: string }>(`${this.apiUrl}/api/files/create`, {
      file_path: filePath
    });
  }

  /**
   * Create new directory
   */
  createDirectory(dirPath: string): Observable<{ message: string }> {
    return this.http.post<{ message: string }>(`${this.apiUrl}/api/files/mkdir`, {
      dir_path: dirPath
    });
  }

  /**
   * Delete file or directory
   */
  deleteItem(path: string, recursive: boolean = false): Observable<{ message: string }> {
    return this.http.delete<{ message: string }>(`${this.apiUrl}/api/files/delete`, {
      body: { path, recursive }
    });
  }

  /**
   * Upload file to directory
   */
  uploadFile(file: File, directoryPath: string = ''): Observable<{ message: string }> {
    const formData = new FormData();
    formData.append('file', file);
    formData.append('directory_path', directoryPath);
    
    return this.http.post<{ message: string }>(`${this.apiUrl}/api/files/upload`, formData);
  }
}

import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { FileService, FileItem } from '../../services/file.service';

@Component({
  selector: 'app-file-picker',
  standalone: true,
  imports: [CommonModule, FormsModule],
  templateUrl: './file-picker.html',
  styleUrl: './file-picker.css'
})
export class FilePickerComponent implements OnInit {
  currentPath: string = '';
  files: FileItem[] = [];
  loading: boolean = false;
  error: string | null = null;
  isCollapsed: boolean = false;
  showCreateDialog: boolean = false;
  createDialogType: 'file' | 'directory' = 'file';
  newItemName: string = '';

  constructor(private fileService: FileService) {}

  ngOnInit(): void {
    this.loadFiles();
  }

  loadFiles(path: string = ''): void {
    this.loading = true;
    this.error = null;
    
    this.fileService.listDirectory(path).subscribe({
      next: (files) => {
        this.files = files;
        this.currentPath = path;
        this.loading = false;
      },
      error: (error) => {
        this.error = 'Failed to load files: ' + error.message;
        this.loading = false;
      }
    });
  }

  onFileClick(file: FileItem): void {
    if (file.isDirectory) {
      this.loadFiles(file.path);
    } else {
      this.selectFile(file.path);
    }
  }

  selectFile(filePath: string): void {
    this.fileService.setSelectedFile(filePath);
    
    // Load file content
    this.fileService.readFile(filePath).subscribe({
      next: (response) => {
        this.fileService.setFileContent(response.content);
        // Auto-collapse accordion when file is selected
        this.isCollapsed = true;
      },
      error: (error) => {
        this.error = 'Failed to read file: ' + error.message;
      }
    });
  }

  goBack(): void {
    if (this.currentPath) {
      const parentPath = this.currentPath.split('/').slice(0, -1).join('/');
      this.loadFiles(parentPath);
    }
  }

  browse(): void {
    // Implement file browser dialog if needed
    console.log('Browse functionality not implemented yet');
  }

  toggleAccordion(): void {
    this.isCollapsed = !this.isCollapsed;
  }

  getSelectedFile(): string | null {
    return this.fileService.getSelectedFile();
  }

  getSelectedFileName(): string {
    const selectedFile = this.getSelectedFile();
    return selectedFile ? selectedFile.split('/').pop() || '' : '';
  }

  showCreateFileDialog(): void {
    this.createDialogType = 'file';
    this.newItemName = '';
    this.showCreateDialog = true;
  }

  showCreateDirectoryDialog(): void {
    this.createDialogType = 'directory';
    this.newItemName = '';
    this.showCreateDialog = true;
  }

  cancelCreate(): void {
    this.showCreateDialog = false;
    this.newItemName = '';
    this.error = null;
  }

  confirmCreate(): void {
    if (!this.newItemName.trim()) {
      this.error = 'Name cannot be empty';
      return;
    }

    // Use the current path if available, otherwise use empty string for root
    let newPath: string;
    if (this.currentPath && this.currentPath.trim() !== '') {
      // If we have a current path, join it with the new item name
      newPath = `${this.currentPath}/${this.newItemName.trim()}`;
    } else {
      // If no current path (we're at root), just use the item name
      newPath = this.newItemName.trim();
    }

    console.log(`Creating ${this.createDialogType}: ${newPath} (currentPath: '${this.currentPath}')`);

    if (this.createDialogType === 'file') {
      this.createFile(newPath);
    } else {
      this.createDirectory(newPath);
    }
  }

  createFile(filePath: string): void {
    this.fileService.createFile(filePath).subscribe({
      next: (response) => {
        this.showCreateDialog = false;
        this.newItemName = '';
        this.error = null;
        this.loadFiles(this.currentPath); // Refresh the list
      },
      error: (error) => {
        this.error = 'Failed to create file: ' + error.error?.detail || error.message;
      }
    });
  }

  createDirectory(dirPath: string): void {
    console.log('Frontend: Creating directory with path:', dirPath);
    this.fileService.createDirectory(dirPath).subscribe({
      next: (response) => {
        console.log('Directory created successfully:', response);
        this.showCreateDialog = false;
        this.newItemName = '';
        this.error = null;
        this.loadFiles(this.currentPath); // Refresh the list
      },
      error: (error) => {
        console.error('Directory creation failed:', error);
        this.error = 'Failed to create directory: ' + (error.error?.detail || error.message);
      }
    });
  }

  deleteItem(file: FileItem, event: Event): void {
    event.stopPropagation(); // Prevent file selection when clicking delete

    const confirmMessage = file.isDirectory ? 
      `Are you sure you want to delete the directory "${file.name}" and all its contents?` :
      `Are you sure you want to delete the file "${file.name}"?`;

    if (confirm(confirmMessage)) {
      this.fileService.deleteItem(file.path, file.isDirectory).subscribe({
        next: (response) => {
          this.loadFiles(this.currentPath); // Refresh the list
          // If the deleted file was selected, clear the selection
          if (this.getSelectedFile() === file.path) {
            this.fileService.setSelectedFile('');
            this.fileService.setFileContent('');
          }
        },
        error: (error) => {
          this.error = 'Failed to delete: ' + error.error?.detail || error.message;
        }
      });
    }
  }
}

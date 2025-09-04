import { Component, OnInit, OnDestroy } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { Subscription } from 'rxjs';
import { FileService } from '../../services/file.service';

@Component({
  selector: 'app-file-editor',
  standalone: true,
  imports: [CommonModule, FormsModule],
  templateUrl: './file-editor.html',
  styleUrl: './file-editor.css'
})
export class FileEditorComponent implements OnInit, OnDestroy {
  fileContent: string = '';
  selectedFile: string | null = null;
  isModified: boolean = false;
  isSaving: boolean = false;
  error: string | null = null;
  success: string | null = null;

  private subscriptions: Subscription = new Subscription();

  constructor(private fileService: FileService) {}

  ngOnInit(): void {
    // Subscribe to selected file changes
    this.subscriptions.add(
      this.fileService.selectedFile$.subscribe(filePath => {
        this.selectedFile = filePath;
        this.isModified = false;
        this.error = null;
        this.success = null;
      })
    );

    // Subscribe to file content changes
    this.subscriptions.add(
      this.fileService.fileContent$.subscribe(content => {
        this.fileContent = content;
        this.isModified = false;
      })
    );
  }

  ngOnDestroy(): void {
    this.subscriptions.unsubscribe();
  }

  onContentChange(): void {
    this.isModified = true;
    this.success = null;
    this.error = null;
  }

  save(): void {
    if (!this.selectedFile || !this.isModified) {
      return;
    }

    this.isSaving = true;
    this.error = null;
    this.success = null;

    this.fileService.saveFile(this.selectedFile, this.fileContent).subscribe({
      next: (response) => {
        this.success = 'File saved successfully!';
        this.isModified = false;
        this.isSaving = false;
        // Update the service state
        this.fileService.setFileContent(this.fileContent);
      },
      error: (error) => {
        this.error = 'Failed to save file: ' + error.message;
        this.isSaving = false;
      }
    });
  }

  reset(): void {
    if (!this.selectedFile) return;
    
    this.fileService.readFile(this.selectedFile).subscribe({
      next: (response) => {
        this.fileContent = response.content;
        this.isModified = false;
        this.error = null;
        this.success = null;
      },
      error: (error) => {
        this.error = 'Failed to reload file: ' + error.message;
      }
    });
  }

  selectAll(): void {
    // This would be handled by the textarea's select() method in a real implementation
    console.log('Select All functionality');
  }

  paste(): void {
    // This would integrate with clipboard API in a real implementation
    console.log('Paste functionality');
  }

  getFileName(): string {
    return this.selectedFile ? this.selectedFile.split('/').pop() || '' : '';
  }
}

import { Component } from '@angular/core';
import { RouterOutlet } from '@angular/router';
import { FilePickerComponent } from './components/file-picker/file-picker';
import { FileEditorComponent } from './components/file-editor/file-editor';

@Component({
  selector: 'app-root',
  standalone: true,
  imports: [RouterOutlet, FilePickerComponent, FileEditorComponent],
  templateUrl: './app.html',
  styleUrl: './app.css'
})
export class AppComponent {
  title = 'File Editor';
}

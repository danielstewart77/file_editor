import { TestBed } from '@angular/core/testing';
import { provideHttpClient } from '@angular/common/http';
import { HttpTestingController, provideHttpClientTesting } from '@angular/common/http/testing';

import { FileService, FileItem } from './file.service';
import { environment } from '../../environments/environment';

describe('FileService', () => {
  let service: FileService;
  let httpMock: HttpTestingController;

  beforeEach(() => {
    TestBed.configureTestingModule({
      providers: [provideHttpClient(), provideHttpClientTesting()]
    });
    service = TestBed.inject(FileService);
    httpMock = TestBed.inject(HttpTestingController);
  });

  afterEach(() => {
    httpMock.verify();
  });

  it('lists directory contents against the environment apiUrl', () => {
    const files: FileItem[] = [{ name: 'a.txt', path: 'a.txt', isDirectory: false }];
    let result: FileItem[] | undefined;

    service.listDirectory('sub').subscribe(r => (result = r));

    const req = httpMock.expectOne(r => r.url === `${environment.apiUrl}/api/files/list`);
    expect(req.request.method).toBe('GET');
    expect(req.request.params.get('path')).toBe('sub');
    req.flush(files);
    expect(result).toEqual(files);
  });

  it('saves file content via POST', () => {
    service.saveFile('a.txt', 'hello').subscribe();

    const req = httpMock.expectOne(`${environment.apiUrl}/api/files/save`);
    expect(req.request.method).toBe('POST');
    expect(req.request.body).toEqual({ file_path: 'a.txt', content: 'hello' });
    req.flush({ message: 'ok' });
  });

  it('tracks selected file state', () => {
    expect(service.getSelectedFile()).toBeNull();
    service.setSelectedFile('b.txt');
    expect(service.getSelectedFile()).toBe('b.txt');
  });
});

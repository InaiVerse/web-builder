import React, { useState } from 'react';
import CodeEditor from './components/CodeEditor';
import Chatbot from './components/Chatbot';
import Sidebar from './components/Sidebar';
import { File, X, Download } from 'lucide-react';
import JSZip from 'jszip';
import { saveAs } from 'file-saver';
import './App.css';

function App() {
  const [projectStructure, setProjectStructure] = useState(null);
  const [activeFile, setActiveFile] = useState(null);

  const handleProjectUpdate = (structure) => {
    setProjectStructure(structure);
    // Automatically select the first file if available
    if (structure.children) {
      const firstFile = structure.children.find(c => c.type === 'file');
      if (firstFile) setActiveFile(firstFile);
    }
  };

  const handleFileSelect = (file) => {
    setActiveFile(file);
  };

  const handleCodeChange = (newCode) => {
    if (activeFile) {
      // Update the content in the project structure (shallow copy for now)
      setActiveFile({ ...activeFile, content: newCode });
    }
  };

  const handleDownloadProject = async () => {
    if (!projectStructure) return;

    const zip = new JSZip();

    const addToZip = (folder, parentPath = '') => {
      folder.children.forEach(child => {
        if (child.type === 'file') {
          zip.file(`${parentPath}${child.name}`, child.content || '');
        } else if (child.type === 'directory') {
          const newPath = `${parentPath}${child.name}/`;
          // Create folder explicitly to ensure empty folders are included
          zip.folder(newPath);
          addToZip(child, newPath);
        }
      });
    };

    // Start from the root's children
    if (projectStructure.children) {
      addToZip(projectStructure);
    }

    const content = await zip.generateAsync({ type: 'blob' });
    saveAs(content, `${projectStructure.name || 'project'}.zip`);
  };

  return (
    <div className="flex h-screen w-screen bg-[#0d0e12] overflow-hidden font-sans text-gray-300">
      {/* Left Side: File Explorer */}
      <div className="w-64 min-w-[250px] flex-shrink-0 z-10 glass-panel border-r-0">
        <Sidebar projectStructure={projectStructure} onFileSelect={handleFileSelect} />
      </div>

      {/* Middle: Code Editor */}
      <div className="flex-1 flex flex-col min-w-0 bg-[#0d0e12] border-r border-white/5 relative z-0">
        {activeFile ? (
          <>
            {/* Editor Tabs & Actions */}
            <div className="flex bg-[#111116] justify-between items-center pr-4 border-b border-white/5 h-10">
              <div className="flex overflow-x-auto h-full">
                <div className="flex items-center gap-2 px-4 bg-[#1e1e24] border-t-2 border-indigo-500 text-gray-200 text-sm min-w-[140px] justify-between cursor-default">
                  <div className="flex items-center gap-2">
                    <File size={14} className="text-blue-400" />
                    <span>{activeFile.name}</span>
                  </div>
                  <X size={14} className="hover:text-white cursor-pointer opacity-50 hover:opacity-100" />
                </div>
              </div>

              {/* Download Button */}
              <button
                onClick={handleDownloadProject}
                className="flex items-center gap-2 px-3 py-1 hover:bg-white/5 rounded text-xs text-gray-400 hover:text-white transition-colors border border-transparent hover:border-white/10"
                title="Download Project"
              >
                <Download size={14} />
                <span>Export</span>
              </button>
            </div>

            {/* Editor Content */}
            <div className="flex-1 relative">
              <CodeEditor
                code={activeFile.content}
                language={activeFile.name.endsWith('.py') ? 'python' : 'javascript'}
                onChange={handleCodeChange}
              />
            </div>
          </>
        ) : (
          <div className="flex-1 flex flex-col items-center justify-center text-gray-500 gap-6 bg-radial-gradient">
            <div className="relative group">
              <div className="absolute -inset-1 bg-gradient-to-r from-indigo-500 to-purple-600 rounded-2xl blur opacity-20 group-hover:opacity-40 transition duration-1000"></div>
              <div className="w-24 h-24 bg-[#1a1a20] rounded-2xl flex items-center justify-center relative border border-white/5">
                <File size={48} strokeWidth={1} className="text-gray-600 group-hover:text-indigo-400 transition-colors duration-500" />
              </div>
            </div>
            <div className="text-center">
              <h3 className="text-lg font-medium text-gray-400 mb-1">No File Selected</h3>
              <p className="text-sm text-gray-600">Select a file from the explorer to start editing</p>
            </div>
          </div>
        )}
      </div>

      {/* Right Side: Chatbot/Preview */}
      <div className="w-[400px] min-w-[350px] max-w-[45%] flex-shrink-0 glass-panel border-l-0 z-10 shadow-2xl">
        <Chatbot onProjectUpdate={handleProjectUpdate} />
      </div>
    </div>
  );
}

export default App;

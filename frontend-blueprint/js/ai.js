// Enhanced AI integration module with beautiful animations
class AIManager {
    constructor() {
        this.currentTab = 'prompt';
        this.uploadedFile = null;
        this.extractedText = null;
        this.generatedContent = null;
        this.progressInterval = null;
        this.currentProgress = 0;
        
        this.setupEventListeners();
    }

    setupEventListeners() {
        // Tab switching with animation
        const tabs = document.querySelectorAll('.tab');
        tabs.forEach(tab => {
            tab.addEventListener('click', (e) => this.handleTabSwitch(e));
        });

        // File upload with drag and drop
        this.setupFileUpload();

        // Generate button
        const generateBtn = document.getElementById('generateBtn');
        if (generateBtn) {
            generateBtn.addEventListener('click', () => this.handleGenerate());
        }
        
        const improvePromptBtn = document.getElementById('improvePromptBtn');
        if (improvePromptBtn) {
            improvePromptBtn.addEventListener('click', () => this.handleImprovePrompt());
        }

        // Success buttons
        const editBtn = document.getElementById('editBtn');
        if (editBtn) {
            editBtn.addEventListener('click', () => this.handleEdit());
        }

        const newBlueprintBtn = document.getElementById('newBlueprintBtn');
        if (newBlueprintBtn) {
            newBlueprintBtn.addEventListener('click', () => this.handleCreateNew());
        }

        const downloadBtn = document.getElementById('downloadBtn');
        if (downloadBtn) {
            downloadBtn.addEventListener('click', () => this.handleDownload());
        }

        // Editor controls
        const backBtn = document.getElementById('backBtn');
        const saveBtn = document.getElementById('saveBtn');
        const titleInput = document.getElementById('titleInput');
        const contentInput = document.getElementById('contentInput');
        
        if (backBtn) {
            backBtn.addEventListener('click', () => this.handleBack());
        }
        
        if (saveBtn) {
            saveBtn.addEventListener('click', () => this.handleSave());
        }
        
        if (contentInput) {
            contentInput.addEventListener('input', () => this.updatePreview());
        }
        
        if (titleInput) {
            titleInput.addEventListener('input', () => this.updatePreview());
        }
    }

    setupFileUpload() {
        const fileUpload = document.getElementById('fileUpload');
        const fileInput = document.getElementById('fileInput');
        const removeFileBtn = document.getElementById('removeFile');

        if (fileUpload && fileInput) {
            // Click to upload
            fileUpload.addEventListener('click', () => {
                fileInput.click();
            });

            // Drag and drop
            fileUpload.addEventListener('dragover', (e) => {
                e.preventDefault();
                fileUpload.classList.add('dragover');
            });

            fileUpload.addEventListener('dragleave', () => {
                fileUpload.classList.remove('dragover');
            });

            fileUpload.addEventListener('drop', (e) => {
                e.preventDefault();
                fileUpload.classList.remove('dragover');
                
                const files = e.dataTransfer.files;
                if (files.length > 0) {
                    this.handleFileSelect(files[0]);
                }
            });

            // File input change
            fileInput.addEventListener('change', (e) => {
                if (e.target.files.length > 0) {
                    this.handleFileSelect(e.target.files[0]);
                }
            });
        }

        // Remove file button
        if (removeFileBtn) {
            removeFileBtn.addEventListener('click', () => {
                this.handleRemoveFile();
            });
        }
    }

    handleTabSwitch(e) {
        const tab = e.currentTarget;
        const tabName = tab.dataset.tab;
        
        // Update tab buttons
        document.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
        tab.classList.add('active');
        
        // Update tab content with animation
        document.querySelectorAll('.tab-content').forEach(content => {
            content.classList.remove('active');
        });
        
        const targetTab = document.getElementById(`${tabName}Tab`);
        if (targetTab) {
            targetTab.classList.add('active');
            targetTab.style.animation = 'fadeIn 0.5s ease-out';
        }
        
        this.currentTab = tabName;
    }

    async handleFileSelect(file) {
        try {
            // Validate file
            const validation = this.validateFile(file);
            if (!validation.valid) {
                toastManager.error(validation.error, { title: '⚠️ File Error' });
                return;
            }

            // Show loading state
            setLoading(true, '📁 Processing file...');
            
            // Upload file
            const result = await api.uploadDocument(file);
            
            if (result.success) {
                this.uploadedFile = file;
                this.extractedText = result.extracted_text;
                this.showUploadPreview(file, result);
                console.error('File uploaded successfully:', result);
            } else {
                throw new Error(result.error || 'File upload failed');
            }
        } catch (error) {
            console.error('File upload error:', error);
            utils.handleError(error, 'File upload');
        } finally {
            setLoading(false);
        }
    }

    validateFile(file) {
        const allowedTypes = ['text/plain', 'text/markdown', 'application/pdf', 
                             'application/msword', 'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
                             // Image types
                             'image/jpeg', 'image/jpg', 'image/png', 'image/gif', 'image/bmp', 'image/webp', 'image/svg+xml'];
        const allowedExtensions = ['.txt', '.md', '.markdown', '.pdf', '.doc', '.docx',
                                  // Image extensions
                                  '.jpg', '.jpeg', '.png', '.gif', '.bmp', '.webp', '.svg'];
        const maxSize = 50 * 1024 * 1024; // 50MB

        // Check file type or extension
        const fileExtension = '.' + file.name.split('.').pop().toLowerCase();
        const isValidType = allowedTypes.includes(file.type) || allowedExtensions.includes(fileExtension);

        if (!isValidType) {
            return {
                valid: false,
                error: 'Unsupported file type. Please upload text (.txt), markdown (.md), PDF (.pdf), Word documents (.doc, .docx), or images (.jpg, .png, .gif, etc.).'
            };
        }

        if (file.size > maxSize) {
            return {
                valid: false,
                error: 'File too large. Maximum size is 50MB.'
            };
        }

        return { valid: true };
    }

    showUploadPreview(file, result) {
        const preview = document.getElementById('uploadPreview');
        const fileName = document.getElementById('fileName');
        const fileSize = document.getElementById('fileSize');
        const extractedText = document.getElementById('extractedText');

        if (preview && fileName && fileSize && extractedText) {
            fileName.textContent = file.name;
            fileSize.textContent = this.formatFileSize(file.size);
            
            // Check if it's an image file
            const imageExtensions = ['.jpg', '.jpeg', '.png', '.gif', '.bmp', '.webp', '.svg'];
            const fileExtension = '.' + file.name.split('.').pop().toLowerCase();
            const isImage = imageExtensions.includes(fileExtension);
            
            if (isImage) {
                // Create image preview
                const imageUrl = URL.createObjectURL(file);
                extractedText.innerHTML = `
                    <h4>�️ Image Preview:</h4>
                    <div style="text-align: center; margin-top: 1rem;">
                        <img src="${imageUrl}" alt="Uploaded image" style="max-width: 100%; max-height: 300px; border-radius: 8px; box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);">
                    </div>
                    <h4 style="margin-top: 1.5rem;">📝 Image Analysis:</h4>
                    <div style="background: #f8f9ff; padding: 1rem; border-radius: 8px; margin-top: 1rem; max-height: 200px; overflow-y: auto;">
                        <p style="color: #4a5568; line-height: 1.6;">${result.extracted_text.substring(0, 500)}${result.extracted_text.length > 500 ? '...' : ''}</p>
                    </div>
                `;
            } else {
                // Show text preview for documents
                extractedText.innerHTML = `
                    <h4>�📝 Extracted Text Preview:</h4>
                    <div style="background: #f8f9ff; padding: 1rem; border-radius: 8px; margin-top: 1rem; max-height: 200px; overflow-y: auto;">
                        <p style="color: #4a5568; line-height: 1.6;">${result.extracted_text.substring(0, 500)}${result.extracted_text.length > 500 ? '...' : ''}</p>
                    </div>
                `;
            }
            
            preview.style.display = 'block';
            preview.style.animation = 'slideInUp 0.5s ease-out';
        }
    }

    handleRemoveFile() {
        this.uploadedFile = null;
        this.extractedText = null;
        
        const preview = document.getElementById('uploadPreview');
        const fileInput = document.getElementById('fileInput');
        
        if (preview) {
            preview.style.display = 'none';
        }
        
        if (fileInput) {
            fileInput.value = '';
        }
        
        toastManager.info('📁 File removed', { duration: 2000 });
    }

    async handleGenerate() {
        try {
            // Validate input
            const prompt = document.getElementById('promptInput').value.trim();
            
            if (this.currentTab === 'prompt' && !prompt) {
                toastManager.error('⚠️ Please enter a prompt to generate a blueprint', { title: 'Input Required' });
                return;
            }
            
            if (this.currentTab === 'upload' && !this.uploadedFile) {
                toastManager.error('⚠️ Please upload a document to generate a blueprint', { title: 'File Required' });
                return;
            }

            // Show loading section
            this.showLoadingSection();
            this.startProgressTracking();

            // Prepare request data
            let requestData;
            if (this.currentTab === 'prompt') {
                requestData = { prompt };
            } else {
                requestData = { content: this.extractedText };
            }

            // Generate blueprint
            const result = await api.generateBlueprint(requestData);
            
            if (result.success) {
                this.stopProgressTracking();
                this.showSuccessSection(result.content);
                toastManager.success('🎉 Blueprint generated successfully!', { duration: 3000 });
            } else {
                throw new Error(result.error || 'Generation failed');
            }
        } catch (error) {
            this.stopProgressTracking();
            utils.handleError(error, 'Blueprint generation');
            this.showInputSection();
        }
    }

    async handleImprovePrompt() {
        // Get current prompt
        const promptInput = document.getElementById('promptInput');
        const currentPrompt = promptInput.value.trim();
        
        if (!currentPrompt) {
            toastManager.error('⚠️ Please enter a prompt to improve', { title: 'Input Required' });
            return;
        }

        if (currentPrompt.length < 5) {
            toastManager.error('⚠️ Prompt is too short to improve (minimum 5 characters)', { title: 'Input Error' });
            return;
        }

        // Show loading state
        const improveBtn = document.getElementById('improvePromptBtn');
        const originalHTML = improveBtn.innerHTML;
        improveBtn.innerHTML = '<span class="btn-icon">⚡</span>';
        improveBtn.disabled = true;
        improveBtn.title = 'Improving...';

        try {
            // Call API to improve prompt
            const result = await api.improvePrompt(currentPrompt);
            
            if (result.success) {
                // Replace the textarea content with improved prompt
                promptInput.value = result.improved_prompt;
                
                // Show success message
                toastManager.success('🔧 Prompt improved successfully!', { duration: 3000 });
                
                // Optional: Show comparison
                console.log('Original prompt:', currentPrompt);
                console.log('Improved prompt:', result.improved_prompt);
            } else {
                throw new Error(result.error || 'Prompt improvement failed');
            }
        } catch (error) {
            utils.handleError(error, 'Prompt improvement');
        } finally {
            // Restore button state
            improveBtn.innerHTML = originalHTML;
            improveBtn.disabled = false;
            improveBtn.title = 'Improve prompt';
        }
    }

    switchTab(tabName) {
        // Update tab buttons
        document.querySelectorAll('.tab').forEach(tab => tab.classList.remove('active'));
        const activeTab = document.querySelector(`[data-tab="${tabName}"]`);
        if (activeTab) {
            activeTab.classList.add('active');
        }
        
        // Update tab content with animation
        document.querySelectorAll('.tab-content').forEach(content => {
            content.classList.remove('active');
        });
        
        const targetTab = document.getElementById(`${tabName}Tab`);
        if (targetTab) {
            targetTab.classList.add('active');
            targetTab.style.animation = 'fadeIn 0.5s ease-out';
        }
        
        this.currentTab = tabName;
    }

    handleTabSwitch(e) {
        const tab = e.currentTarget;
        const tabName = tab.dataset.tab;
        this.switchTab(tabName);
    }

    showLoadingSection() {
        this.hideAllSections();
        const loadingSection = document.getElementById('loadingSection');
        if (loadingSection) {
            loadingSection.style.display = 'block';
            loadingSection.style.animation = 'fadeInUp 0.8s ease-out';
        }
    }

    startProgressTracking() {
        this.currentProgress = 0;
        const progressBar = document.getElementById('progressBar');
        const progressText = document.getElementById('progressText');
        
        if (progressBar && progressText) {
            progressBar.style.width = '0%';
            progressText.textContent = 'Initializing...';
        }

        // Simulate progress
        this.progressInterval = setInterval(() => {
            this.currentProgress = Math.min(this.currentProgress + Math.random() * 10, 90);
            this.updateProgress(this.currentProgress, 'Processing...');
        }, 1000);
    }

    stopProgressTracking() {
        if (this.progressInterval) {
            clearInterval(this.progressInterval);
            this.progressInterval = null;
        }
        
        // Complete progress
        this.updateProgress(100, 'Complete!');
    }

    updateProgress(progress, text) {
        const progressBar = document.getElementById('progressBar');
        const progressText = document.getElementById('progressText');
        
        if (progressBar && progressText) {
            progressBar.style.width = `${progress}%`;
            progressText.textContent = text || `Processing... ${Math.round(progress)}%`;
        }
    }

    showSuccessSection(content) {
        this.hideAllSections();
        const successSection = document.getElementById('successSection');
        if (successSection) {
            successSection.style.display = 'block';
            successSection.style.animation = 'fadeInUp 0.8s ease-out';
            
            // Store content for editing
            this.generatedContent = content;
            
            // Display the blueprint in the preview
            this.displayBlueprintPreview(content);
        }
    }

    displayBlueprintPreview(content) {
        const previewContainer = document.getElementById('generatedPreview');
        if (previewContainer) {
            // Convert markdown to HTML and display immediately
            const htmlContent = this.markdownToHtml(content);
            previewContainer.innerHTML = htmlContent;
            
            // Add fade-in animation for the entire content
            previewContainer.style.opacity = '0';
            previewContainer.style.transform = 'translateY(20px)';
            
            // Trigger animation
            setTimeout(() => {
                previewContainer.style.transition = 'all 0.5s ease-out';
                previewContainer.style.opacity = '1';
                previewContainer.style.transform = 'translateY(0)';
            }, 100);
        }
    }

    markdownToHtml(markdown) {
        // Convert markdown to HTML with comprehensive technical blueprint format
        let html = markdown
            // App Name section with emoji
            .replace(/^App Name: 🏢 (.*$)/gim, '<h1 class="app-name">$1</h1>')
            // Core Features section
            .replace(/^Core Features:$/gim, '<h2 class="section-title">🚀 Core Features</h2>')
            // Feature items with emoji and bold format
            .replace(/^([🔍👥🖼️📧🤖📰]) \*\*([^*]+)\*\*: (.+)$/gim, '<div class="feature-line"><span class="emoji">$1</span> <strong>$2:</strong> $3</div>')
            
            // Technical Architecture section
            .replace(/^Technical Architecture:$/gim, '<h2 class="section-title">🏗️ Technical Architecture</h2>')
            .replace(/^🏗️ \*\*([^*]+)\*\*: (.+)$/gim, '<div class="tech-line"><span class="emoji">🏗️</span> <strong>$1:</strong> $2</div>')
            .replace(/^🌐 \*\*([^*]+)\*\*: (.+)$/gim, '<div class="tech-line"><span class="emoji">🌐</span> <strong>$1:</strong> $2</div>')
            .replace(/^⚙️ \*\*([^*]+)\*\*: (.+)$/gim, '<div class="tech-line"><span class="emoji">⚙️</span> <strong>$1:</strong> $2</div>')
            .replace(/^🗄️ \*\*([^*]+)\*\*: (.+)$/gim, '<div class="tech-line"><span class="emoji">🗄️</span> <strong>$1:</strong> $2</div>')
            
            // API Specifications with bullet points - handle dynamic content
            .replace(/^🔌 \*\*API Specifications\*\*: (.*)$/gim, '<div class="tech-line"><span class="emoji">🔌</span> <strong>API Specifications:</strong> $1</div>')
            .replace(/^🔌 \*\*API Specifications\*\*:$/gim, '<div class="tech-line"><span class="emoji">🔌</span> <strong>API Specifications:</strong></div>')
            .replace(/^• (GET|POST|PUT|DELETE|PATCH) .+$/gim, '<div class="api-endpoint">• $&</div>')
            .replace(/^• .+$/gim, '<div class="api-endpoint">• $&</div>')
            
            .replace(/^🔄 \*\*([^*]+)\*\*: (.+)$/gim, '<div class="tech-line"><span class="emoji">🔄</span> <strong>$1:</strong> $2</div>')
            
            // Development Stack section
            .replace(/^Development Stack:$/gim, '<h2 class="section-title">💻 Development Stack</h2>')
            .replace(/^🎨 \*\*([^*]+)\*\*: (.+)$/gim, '<div class="stack-line"><span class="emoji">🎨</span> <strong>$1:</strong> $2</div>')
            .replace(/^⚡ \*\*([^*]+)\*\*: (.+)$/gim, '<div class="stack-line"><span class="emoji">⚡</span> <strong>$1:</strong> $2</div>')
            .replace(/^📊 \*\*([^*]+)\*\*: (.+)$/gim, '<div class="stack-line"><span class="emoji">📊</span> <strong>$1:</strong> $2</div>')
            .replace(/^🛠️ \*\*([^*]+)\*\*: (.+)$/gim, '<div class="stack-line"><span class="emoji">🛠️</span> <strong>$1:</strong> $2</div>')
            .replace(/^🔐 \*\*([^*]+)\*\*: (.+)$/gim, '<div class="stack-line"><span class="emoji">🔐</span> <strong>$1:</strong> $2</div>')
            
            // Implementation Plan section
            .replace(/^Implementation Plan:$/gim, '<h2 class="section-title">📅 Implementation Plan</h2>')
            .replace(/^📅 \*\*([^*]+)\*\*: (.+)$/gim, '<div class="phase-line"><span class="emoji">📅</span> <strong>$1:</strong> $2</div>')
            .replace(/^🏗️ \*\*([^*]+)\*\*: (.+)$/gim, '<div class="phase-line"><span class="emoji">🏗️</span> <strong>$1:</strong> $2</div>')
            .replace(/^🎨 \*\*([^*]+)\*\*: (.+)$/gim, '<div class="phase-line"><span class="emoji">🎨</span> <strong>$1:</strong> $2</div>')
            .replace(/^🧪 \*\*([^*]+)\*\*: (.+)$/gim, '<div class="phase-line"><span class="emoji">🧪</span> <strong>$1:</strong> $2</div>')
            .replace(/^🚀 \*\*([^*]+)\*\*: (.+)$/gim, '<div class="phase-line"><span class="emoji">🚀</span> <strong>$1:</strong> $2</div>')
            
            // Style Guidelines section
            .replace(/^Style Guidelines:$/gim, '<h2 class="section-title">🎨 Style Guidelines</h2>')
            .replace(/^🎨 Primary color: (.+)$/gim, '<div class="style-line"><span class="emoji">🎨</span> <strong>Primary color:</strong> $1</div>')
            .replace(/^🖼️ Background color: (.+)$/gim, '<div class="style-line"><span class="emoji">🖼️</span> <strong>Background color:</strong> $1</div>')
            .replace(/^✨ Accent color: (.+)$/gim, '<div class="style-line"><span class="emoji">✨</span> <strong>Accent color:</strong> $1</div>')
            .replace(/^📝 Headline font: (.+)$/gim, '<div class="style-line"><span class="emoji">📝</span> <strong>Headline font:</strong> $1</div>')
            .replace(/^([🎭📐🌟]) \*\*([^*]+)\*\*: (.+)$/gim, '<div class="style-line"><span class="emoji">$1</span> <strong>$2:</strong> $3</div>')
            
            // Project Notes section (NO Additional Resources)
            .replace(/^Project Notes:$/gim, '<h2 class="section-title">📋 Project Notes</h2>')
            .replace(/^📋 \*\*([^*]+)\*\*: (.+)$/gim, '<div class="notes-line"><span class="emoji">📋</span> <strong>$1:</strong> $2</div>')
            .replace(/^🚨 \*\*([^*]+)\*\*: (.+)$/gim, '<div class="notes-line"><span class="emoji">🚨</span> <strong>$1:</strong> $2</div>')
            .replace(/^💡 \*\*([^*]+)\*\*: (.+)$/gim, '<div class="notes-line"><span class="emoji">💡</span> <strong>$1:</strong> $2</div>')
            
            // Remove any Additional Resources section completely
            .replace(/📚 \*\*Additional Resources\*\*:.*$(\n.*)*/gim, '')
            .replace(/📚 \*\*Additional Resources\*\*:.*$/gim, '')
            
            // Convert line breaks to HTML with proper spacing and section wrapping
            .replace(/\n\n/g, '</div><div class="blueprint-section">')
            .replace(/\n/g, '<br>');
        
        // Wrap in blueprint container if not already wrapped
        if (!html.startsWith('<')) {
            html = '<div class="blueprint-content">' + html + '</div>';
        }
        
        return html;
    }

    showInputSection() {
        this.hideAllSections();
        const inputSection = document.getElementById('inputSection');
        if (inputSection) {
            inputSection.style.display = 'block';
            inputSection.style.animation = 'fadeInUp 0.8s ease-out';
        }
    }

    hideAllSections() {
        const sections = ['inputSection', 'loadingSection', 'editorSection', 'successSection'];
        sections.forEach(sectionId => {
            const section = document.getElementById(sectionId);
            if (section) {
                section.style.display = 'none';
            }
        });
    }

    handleBack() {
        this.showSuccessSection(this.generatedContent);
    }

    handleEdit() {
        if (!this.generatedContent) return;
        
        this.showEditorSection(this.generatedContent);
    }

    showEditorSection(content) {
        this.hideAllSections();
        const editorSection = document.getElementById('editorSection');
        const contentInput = document.getElementById('contentInput');
        const titleInput = document.getElementById('titleInput');
        
        if (editorSection && contentInput && titleInput) {
            editorSection.style.display = 'block';
            editorSection.style.animation = 'fadeInUp 0.8s ease-out';
            
            // Set content
            contentInput.value = content;
            titleInput.value = this.extractTitle(content);
            
            // Update preview
            this.updatePreview();
            
            // Focus on title input
            titleInput.focus();
        }
    }

    extractTitle(content) {
        const lines = content.split('\n');
        for (const line of lines) {
            const trimmed = line.trim();
            if (trimmed.startsWith('# ')) {
                return trimmed.substring(2).trim();
            }
        }
        return 'Untitled Blueprint';
    }

    updatePreview() {
        const titleInput = document.getElementById('titleInput');
        const contentInput = document.getElementById('contentInput');
        const previewContent = document.getElementById('previewContent');
        
        if (titleInput && contentInput && previewContent) {
            const title = titleInput.value || 'Untitled Blueprint';
            const content = contentInput.value;
            
            let html = `<h1>${title}</h1>`;
            html += utils.parseMarkdown(content);
            
            previewContent.innerHTML = html;
        }
    }

    async handleSave() {
        try {
            const titleInput = document.getElementById('titleInput');
            const contentInput = document.getElementById('contentInput');
            
            if (titleInput && contentInput) {
                const title = titleInput.value || 'Untitled Blueprint';
                const content = contentInput.value;
                
                // Save to data folder via API
                const saveResponse = await fetch('http://localhost:2020/api/ai/save-blueprint', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({
                        title: title,
                        content: content,
                        prompt: this.currentTab === 'prompt' ? document.getElementById('promptInput').value : null,
                        tone: 'professional',
                        detail_level: 'comprehensive',
                        tokens_used: 0,
                        model_used: 'llama-3.1-8b-instant'
                    })
                });
                
                if (saveResponse.ok) {
                    const result = await saveResponse.json();
                    console.log('Blueprint saved to data folder:', result);
                    toastManager.success(`💾 Blueprint saved to data folder as ${result.filename}!`, { duration: 3000 });
                } else {
                    console.error('Failed to save to data folder:', await saveResponse.text());
                    toastManager.error('❌ Failed to save to data folder', { duration: 3000 });
                }
            }
        } catch (error) {
            console.error('Error saving blueprint:', error);
            toastManager.error('❌ Failed to save blueprint', { duration: 3000 });
        }
    }

    downloadBlueprint(title, content) {
        const filename = `${title.toLowerCase().replace(/[^a-z0-9]+/g, '-')}.md`;
        const blob = new Blob([content], { type: 'text/markdown' });
        const url = URL.createObjectURL(blob);
        
        const a = document.createElement('a');
        a.href = url;
        a.download = filename;
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        URL.revokeObjectURL(url);
        
        toastManager.success('💾 Blueprint saved successfully!', { duration: 3000 });
    }

    handleCreateNew() {
        this.resetForm();
        this.showInputSection();
        toastManager.info('🔄 Ready to create a new blueprint!', { duration: 2000 });
    }

    handleDownload() {
        if (this.generatedContent) {
            const title = this.extractTitle(this.generatedContent);
            this.downloadBlueprint(title, this.generatedContent);
        }
    }

    resetForm() {
        // Reset prompt
        const promptInput = document.getElementById('promptInput');
        if (promptInput) {
            promptInput.value = '';
        }
        
        // Reset file upload
        this.handleRemoveFile();
        
        // Reset generated content
        this.generatedContent = null;
        this.uploadedFile = null;
        this.extractedText = null;
        this.originalContent = '';
    }

    handleGenerationUpdate(data) {
        console.log('Generation update:', data);
        
        // Update loading UI based on status
        if (data.status === 'processing') {
            this.updateProgress(data.progress || 0, 'Generating blueprint...');
        } else if (data.status === 'completed') {
            this.updateProgress(100, 'Complete!');
        } else if (data.status === 'failed') {
            this.stopProgressTracking();
            toastManager.error('❌ Blueprint generation failed');
        }
    }

    formatFileSize(bytes) {
        if (bytes === 0) return '0 Bytes';
        const k = 1024;
        const sizes = ['Bytes', 'KB', 'MB', 'GB'];
        const i = Math.floor(Math.log(bytes) / Math.log(k));
        return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
    }
}

// Initialize AI Manager when DOM is ready
document.addEventListener('DOMContentLoaded', () => {
    window.aiManager = new AIManager();
});

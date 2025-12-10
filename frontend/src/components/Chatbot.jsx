import React, { useState, useRef, useEffect } from 'react';
import { Send, Paperclip, FileCode, ArrowUp } from 'lucide-react';
import axios from 'axios';

const Chatbot = ({ onProjectUpdate }) => {
    const [messages, setMessages] = useState([
        { role: 'assistant', content: 'Hello! I am your AI Project Builder. Describe your project or upload files to get started.' }
    ]);
    const [input, setInput] = useState('');
    const [files, setFiles] = useState([]);
    const [isLoading, setIsLoading] = useState(false);
    const [sessionId, setSessionId] = useState(null);
    const fileInputRef = useRef(null);
    const messagesEndRef = useRef(null);

    // Generate session ID on mount
    useEffect(() => {
        const newSessionId = `session_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`;
        setSessionId(newSessionId);
        console.log('New session created:', newSessionId);
    }, []);

    const scrollToBottom = () => {
        messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
    };

    useEffect(() => {
        scrollToBottom();
    }, [messages]);

    const handleFileChange = (e) => {
        if (e.target.files) {
            setFiles(Array.from(e.target.files));
        }
    };

    const handleSubmit = async (e) => {
        e.preventDefault();
        if (!input.trim() && files.length === 0) return;

        // Read file contents
        const fileContents = await Promise.all(files.map(file => {
            return new Promise((resolve, reject) => {
                const reader = new FileReader();
                reader.onload = (e) => resolve({
                    name: file.name,
                    content: e.target.result
                });
                reader.onerror = (e) => reject(e);
                reader.readAsText(file);
            });
        }));

        const userMessage = { role: 'user', content: input, files: files.map(f => f.name) };
        setMessages(prev => [...prev, userMessage]);
        setIsLoading(true);

        try {
            // Assuming backend is running on localhost:8000
            const response = await axios.post('http://localhost:2020/chat', {
                message: input,
                files: fileContents, // Send full content
                session_id: sessionId
            }, {
                headers: {
                    'Content-Type': 'application/json',
                },
            });

            const data = response.data;

            // Update session_id if backend returns a new one
            if (data.session_id && data.session_id !== sessionId) {
                setSessionId(data.session_id);
            }

            const botMessage = { role: 'assistant', content: data.response };
            setMessages(prev => [...prev, botMessage]);

            if (data.project_structure) {
                onProjectUpdate(data.project_structure);
                // Add a system message for file creation log effect
                setMessages(prev => [...prev, {
                    role: 'system',
                    content: 'Project structure generated.',
                    details: data.project_structure
                }]);
            }

        } catch (error) {
            console.error('Error sending message:', error);
            setMessages(prev => [...prev, { role: 'assistant', content: 'Sorry, something went wrong.' }]);
        } finally {
            setIsLoading(false);
            setInput('');
            setFiles([]);
            if (fileInputRef.current) fileInputRef.current.value = '';
        }
    };

    return (
        <div className="flex flex-col h-full bg-[#111116] border-l border-white/10 font-sans relative">
            {/* Header */}
            <div className="h-14 border-b border-white/5 flex items-center justify-between px-6 bg-[#111116]/50 backdrop-blur-md z-10">
                <div className="flex items-center gap-2 text-white font-medium">
                    <div className="w-2 h-2 rounded-full bg-emerald-500 animate-pulse"></div>
                    AI Architect
                </div>
                <div className="text-xs text-white/40 uppercase tracking-widest font-bold">
                    Performa
                </div>
            </div>

            <div className="flex-1 overflow-y-auto p-4 space-y-6 custom-scrollbar relative">
                {messages.map((msg, index) => (
                    <div key={index} className={`flex flex-col ${msg.role === 'user' ? 'items-end' : 'items-start'} animate-fadeIn`}>
                        {msg.role === 'system' ? (
                            <div className="w-full max-w-[90%] mx-auto mt-4 mb-2">
                                <div className="bg-[#1a1a20] border border-emerald-500/20 rounded-xl overflow-hidden shadow-lg">
                                    <div className="bg-emerald-500/10 px-4 py-3 border-b border-emerald-500/10 flex items-center justify-between">
                                        <span className="text-emerald-400 text-sm font-medium flex items-center gap-2">
                                            <span className="w-5 h-5 rounded-full bg-emerald-500/20 flex items-center justify-center text-xs">✓</span>
                                            Project Generated
                                        </span>
                                        <span className="text-xs text-emerald-500/50 font-mono">
                                            {msg.details.children?.length || 0} items
                                        </span>
                                    </div>
                                    <div className="p-3 bg-[#111116]/50">
                                        <div className="flex items-center gap-2 text-white/70 text-sm mb-2">
                                            <div className="p-1 rounded bg-[#2a2d2e]"><FileCode size={14} className="text-blue-400" /></div>
                                            <span className="font-semibold text-white/90">{msg.details.name}</span>
                                        </div>
                                        <div className="pl-8 text-xs text-white/40 space-y-1 font-mono max-h-32 overflow-y-auto custom-scrollbar">
                                            {msg.details.children && msg.details.children.slice(0, 5).map((child, i) => (
                                                <div key={i} className="flex items-center gap-2">
                                                    <span>{child.type === 'directory' ? '📁' : '📄'}</span>
                                                    <span className="truncate">{child.name}</span>
                                                </div>
                                            ))}
                                            {msg.details.children && msg.details.children.length > 5 && (
                                                <div className="text-white/20 italic pl-6">
                                                    + {msg.details.children.length - 5} more files...
                                                </div>
                                            )}
                                        </div>
                                    </div>
                                </div>
                            </div>
                        ) : (
                            <div className={`max-w-[85%] rounded-2xl p-4 text-sm shadow-md transition-all ${msg.role === 'user'
                                    ? 'bg-gradient-to-br from-indigo-600 to-violet-600 text-white rounded-tr-sm'
                                    : 'bg-[#1a1a20] border border-white/5 text-gray-200 rounded-tl-sm'
                                }`}>
                                <p className="whitespace-pre-wrap leading-relaxed opacity-90">{msg.content}</p>
                                {msg.files && msg.files.length > 0 && (
                                    <div className="mt-3 pt-3 border-t border-white/10 flex flex-wrap gap-2">
                                        {msg.files.map((f, i) => (
                                            <span key={i} className="text-xs bg-black/20 px-2 py-1 rounded-md flex items-center gap-1 text-white/70 border border-white/5">
                                                <FileCode size={10} /> {f}
                                            </span>
                                        ))}
                                    </div>
                                )}
                            </div>
                        )}
                        <span className="text-[10px] text-white/20 mt-1 px-1">
                            {msg.role === 'user' ? 'You' : 'AI'}
                        </span>
                    </div>
                ))}
                {isLoading && (
                    <div className="flex items-center gap-2 text-white/40 text-sm pl-2">
                        <div className="flex space-x-1">
                            <div className="w-1.5 h-1.5 bg-indigo-500 rounded-full animate-bounce" style={{ animationDelay: '0s' }}></div>
                            <div className="w-1.5 h-1.5 bg-indigo-500 rounded-full animate-bounce" style={{ animationDelay: '0.1s' }}></div>
                            <div className="w-1.5 h-1.5 bg-indigo-500 rounded-full animate-bounce" style={{ animationDelay: '0.2s' }}></div>
                        </div>
                        Thinking...
                    </div>
                )}
                <div ref={messagesEndRef} />
            </div>

            {/* Input Area */}
            <div className="p-4 bg-[#111116] border-t border-white/5">
                <form onSubmit={handleSubmit} className="relative max-w-2xl mx-auto">
                    {files.length > 0 && (
                        <div className="absolute bottom-full mb-3 left-0 w-full">
                            <div className="flex gap-2 overflow-x-auto pb-2 custom-scrollbar">
                                {files.map((f, i) => (
                                    <span key={i} className="text-xs bg-[#1a1a20] text-emerald-400 px-3 py-1.5 rounded-full flex items-center gap-2 border border-emerald-500/20 shadow-sm whitespace-nowrap">
                                        <FileCode size={12} /> {f.name}
                                        <button type="button" onClick={() => setFiles(files.filter((_, idx) => idx !== i))} className="hover:text-white">×</button>
                                    </span>
                                ))}
                            </div>
                        </div>
                    )}

                    <div className="bg-[#1a1a20] rounded-xl border border-white/10 focus-within:border-indigo-500/50 focus-within:ring-1 focus-within:ring-indigo-500/50 transition-all shadow-lg flex items-center p-1.5 gap-2">
                        <button
                            type="button"
                            onClick={() => fileInputRef.current?.click()}
                            className="p-2 text-white/40 hover:text-white hover:bg-white/5 rounded-lg transition-colors"
                            title="Attach Files"
                        >
                            <Paperclip size={18} />
                        </button>

                        <input
                            type="file"
                            multiple
                            ref={fileInputRef}
                            onChange={handleFileChange}
                            className="hidden"
                        />

                        <input
                            type="text"
                            value={input}
                            onChange={(e) => setInput(e.target.value)}
                            placeholder="Describe your project..."
                            className="flex-1 bg-transparent text-gray-200 placeholder-white/20 text-sm focus:outline-none min-w-0"
                        />

                        <button
                            type="submit"
                            disabled={isLoading || (!input.trim() && files.length === 0)}
                            className={`p-2 rounded-lg transition-all transform hover:scale-105 active:scale-95 ${input.trim() || files.length > 0
                                    ? 'bg-indigo-600 text-white shadow-lg shadow-indigo-500/25'
                                    : 'bg-white/5 text-white/20 cursor-not-allowed'
                                }`}
                        >
                            <Send size={18} />
                        </button>
                    </div>
                </form>
            </div>
        </div>
    );
};

export default Chatbot;

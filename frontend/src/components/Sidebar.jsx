import React, { useState } from 'react';
import { Folder, File, ChevronRight, ChevronDown, Files, Search, Box } from 'lucide-react';

const FileTreeItem = ({ item, level = 0, onSelect }) => {
    const [isOpen, setIsOpen] = useState(true);

    if (item.type === 'file') {
        return (
            <div
                className="flex items-center gap-2 py-1.5 px-3 hover:bg-white/5 cursor-pointer text-gray-400 hover:text-gray-100 transition-colors text-sm border-l-2 border-transparent hover:border-indigo-500"
                style={{ paddingLeft: `${level * 12 + 16}px` }}
                onClick={() => onSelect(item)}
            >
                <File size={14} className="text-blue-400/80" />
                <span>{item.name}</span>
            </div>
        );
    }

    return (
        <div>
            <div
                className="flex items-center gap-1.5 py-1.5 px-3 hover:bg-white/5 cursor-pointer text-gray-300 hover:text-white transition-colors text-sm font-medium"
                style={{ paddingLeft: `${level * 12 + 8}px` }}
                onClick={() => setIsOpen(!isOpen)}
            >
                <div className="text-white/40 transform transition-transform duration-200" style={{ transform: isOpen ? 'rotate(0deg)' : 'rotate(-90deg)' }}>
                    <ChevronDown size={14} />
                </div>
                <Folder size={14} className="text-amber-400/80" fill={isOpen ? "currentColor" : "none"} />
                <span>{item.name}</span>
            </div>
            {isOpen && item.children && (
                <div className="animate-slideDown overflow-hidden">
                    {item.children.map((child, index) => (
                        <FileTreeItem key={index} item={child} level={level + 1} onSelect={onSelect} />
                    ))}
                </div>
            )}
        </div>
    );
};

const Sidebar = ({ projectStructure, onFileSelect }) => {
    return (
        <div className="flex h-full bg-[#111116] border-r border-white/10 font-sans">
            {/* Activity Bar */}
            <div className="w-14 bg-[#0d0e12] flex flex-col items-center py-6 gap-6 border-r border-white/5 z-20">
                <div className="p-2 cursor-pointer text-indigo-400 bg-indigo-500/10 rounded-lg relative group">
                    <Files size={22} strokeWidth={1.5} />
                    <div className="absolute left-0 top-2 bottom-2 w-1 bg-indigo-500 rounded-r-full -ml-3"></div>
                </div>
                <div className="p-2 cursor-pointer text-white/40 hover:text-white transition-colors">
                    <Search size={22} strokeWidth={1.5} />
                </div>

            </div>

            {/* Explorer */}
            <div className="flex-1 flex flex-col min-w-0 bg-[#111116]">
                <div className="h-14 flex items-center px-5 text-xs font-bold text-white/50 tracking-widest uppercase border-b border-white/5 bg-[#111116]/50">
                    Explorer
                </div>
                <div className="flex-1 overflow-y-auto custom-scrollbar p-2">
                    {projectStructure ? (
                        <div className="mt-2">
                            <div className="px-3 py-2 text-xs font-bold text-indigo-400 uppercase tracking-widest mb-2 flex items-center gap-2">
                                <Box size={12} />
                                {projectStructure.name}
                            </div>
                            <FileTreeItem item={projectStructure} onSelect={onFileSelect} />
                        </div>
                    ) : (
                        <div className="h-full flex flex-col items-center justify-center text-white/20 gap-3">
                            <div className="w-16 h-16 rounded-2xl bg-white/5 flex items-center justify-center border border-white/5">
                                <Box size={32} strokeWidth={1} />
                            </div>
                            <div className="text-sm">No project loaded</div>
                        </div>
                    )}
                </div>
            </div>
        </div>
    );
};

export default Sidebar;

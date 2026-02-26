"use client";

import { useCallback } from "react";
import { useDropzone } from "react-dropzone";
import { FileUp, X, FileText } from "lucide-react";

interface PdfViewerProps {
    pdfUrl: string | null;
    fileName: string | null;
    onFileUpload: (file: File) => void;
    onClose: () => void;
}

export default function PdfViewer({
    pdfUrl,
    fileName,
    onFileUpload,
    onClose,
}: PdfViewerProps) {
    const onDrop = useCallback(
        (acceptedFiles: File[]) => {
            if (acceptedFiles.length > 0) {
                onFileUpload(acceptedFiles[0]);
            }
        },
        [onFileUpload]
    );

    const { getRootProps, getInputProps, isDragActive } = useDropzone({
        onDrop,
        accept: {
            "application/pdf": [".pdf"],
        },
        multiple: false,
    });

    if (!pdfUrl) {
        // Drop zone placeholder
        return (
            <div className="flex flex-col h-screen bg-muted/30">
                <div
                    {...getRootProps()}
                    className={`flex-1 flex flex-col items-center justify-center cursor-pointer transition-colors duration-200 m-4 rounded-2xl border-2 border-dashed ${isDragActive
                            ? "border-primary bg-primary/5"
                            : "border-muted-foreground/20 hover:border-primary/50 hover:bg-muted/50"
                        }`}
                >
                    <input {...getInputProps()} />
                    <FileUp
                        className={`h-16 w-16 mb-4 transition-colors ${isDragActive ? "text-primary" : "text-muted-foreground/40"
                            }`}
                    />
                    <h3 className="text-lg font-medium text-foreground mb-2">
                        Upload PDF
                    </h3>
                    <p className="text-sm text-muted-foreground text-center max-w-xs">
                        {isDragActive
                            ? "Drop the PDF here..."
                            : "Drag & drop a PDF file here, or click to browse"}
                    </p>
                </div>
            </div>
        );
    }

    // PDF viewer
    return (
        <div className="flex flex-col h-screen bg-muted/30">
            {/* Header */}
            <div className="flex items-center justify-between px-4 py-3 border-b bg-background/80 backdrop-blur">
                <div className="flex items-center space-x-2 min-w-0">
                    <FileText className="h-4 w-4 text-primary flex-shrink-0" />
                    <span className="text-sm font-medium truncate">{fileName}</span>
                </div>
                <button
                    onClick={onClose}
                    className="p-1.5 rounded-md hover:bg-muted transition-colors flex-shrink-0"
                    title="Close PDF"
                >
                    <X className="h-4 w-4" />
                </button>
            </div>

            {/* PDF iframe */}
            <div className="flex-1 overflow-hidden">
                <iframe
                    src={pdfUrl}
                    className="w-full h-full border-0"
                    title={fileName || "PDF Viewer"}
                />
            </div>
        </div>
    );
}

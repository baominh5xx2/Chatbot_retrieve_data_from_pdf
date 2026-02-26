"use client";

import { useEffect, useRef, useState, useMemo, useCallback } from "react";
import { useRouter } from "next/navigation";
import { useChat } from "ai/react";
// Import FileText, X from lucide-react if not present, but it was already assuming they exist based on the previous target block, I will make sure they are imported:
import { Send, User, MessageSquare, Paperclip, FileText, X, Trash2 } from "lucide-react";
import DashboardLayout from "@/components/layout/dashboard-layout";
import PdfViewer from "@/components/pdf/pdf-viewer";
import { api, ApiError } from "@/lib/api";
import { useToast } from "@/components/ui/use-toast";
import { Answer } from "@/components/chat/answer";

interface ChatMessage {
    id: number;
    content: string;
    role: "assistant" | "user";
    created_at: string;
}

interface ChatData {
    id: number;
    title: string;
    knowledge_base_ids: number[];
    messages: ChatMessage[];
}

interface Citation {
    id: number;
    text: string;
    metadata: Record<string, any>;
}

declare module "ai/react" {
    interface Message {
        citations?: Citation[];
    }
}

export default function ChatPage() {
    const router = useRouter();
    const messagesEndRef = useRef<HTMLDivElement>(null);
    const fileInputRef = useRef<HTMLInputElement>(null);
    const { toast } = useToast();
    const [chatId, setChatId] = useState<number | null>(null);
    const [isCreating, setIsCreating] = useState(false);
    const [pendingMessage, setPendingMessage] = useState("");

    // PDF state
    const [pdfUrl, setPdfUrl] = useState<string | null>(null);
    const [pdfFileName, setPdfFileName] = useState<string | null>(null);
    const [pdfFile, setPdfFile] = useState<File | null>(null);
    const [isUploadingPdf, setIsUploadingPdf] = useState(false);

    const {
        messages,
        input,
        handleInputChange,
        handleSubmit: chatSubmit,
        isLoading,
        setMessages,
        setInput,
        append,
    } = useChat({
        api: chatId ? `/api/chat/${chatId}/messages` : "",
    });

    // Load most recent chat on mount
    useEffect(() => {
        loadRecentChat();
    }, []);

    useEffect(() => {
        scrollToBottom();
    }, [messages]);

    // When chatId is set and there's a pending message, send it
    useEffect(() => {
        if (chatId && pendingMessage) {
            setInput(pendingMessage);
            setPendingMessage("");
            setTimeout(() => {
                const form = document.getElementById("chat-form") as HTMLFormElement;
                if (form) form.requestSubmit();
            }, 100);
        }
    }, [chatId, pendingMessage]);

    const loadRecentChat = async () => {
        try {
            const chats = await api.get("/api/chat");
            if (chats && chats.length > 0) {
                const recentChat = chats[0];
                setChatId(recentChat.id);
                const data: ChatData = await api.get(`/api/chat/${recentChat.id}`);
                const formattedMessages = data.messages.map((msg) => formatMessage(msg));
                setMessages(formattedMessages);
            }
        } catch (error) {
            console.error("Failed to load chats:", error);
        }
    };

    const formatMessage = (msg: ChatMessage) => {
        if (msg.role !== "assistant" || !msg.content)
            return { id: msg.id.toString(), role: msg.role, content: msg.content };

        try {
            if (!msg.content.includes("__LLM_RESPONSE__")) {
                return { id: msg.id.toString(), role: msg.role, content: msg.content };
            }

            const [base64Part, responseText] = msg.content.split("__LLM_RESPONSE__");
            const contextData = base64Part
                ? (JSON.parse(atob(base64Part.trim())) as {
                    context: Array<{ page_content: string; metadata: Record<string, any> }>;
                })
                : null;

            const citations: Citation[] =
                contextData?.context.map((c, i) => ({
                    id: i + 1,
                    text: c.page_content,
                    metadata: c.metadata,
                })) || [];

            return { id: msg.id.toString(), role: msg.role, content: responseText || "", citations };
        } catch (e) {
            console.error("Failed to process message:", e);
            return { id: msg.id.toString(), role: msg.role, content: msg.content };
        }
    };

    const ensureActiveKbId = async (): Promise<number> => {
        let kbs = await api.get("/api/knowledge-base");
        if (!kbs || kbs.length === 0) {
            const newKb = await api.post("/api/knowledge-base", {
                name: "Default Knowledge Base",
                description: "Automatically created default knowledge base.",
                urls: [],
            });
            kbs = [newKb];
        }
        return kbs[0].id;
    };

    const createChatAndSend = async (messageText: string) => {
        setIsCreating(true);
        try {
            let activeKbId: number;

            // If the chat already has an active KB from a previous PDF upload attempt, try to find it
            // Otherwise, grab or create the default KB
            try {
                if (chatId) {
                    const chatDetails: ChatData = await api.get(`/api/chat/${chatId}`);
                    activeKbId = chatDetails.knowledge_base_ids[0];
                } else {
                    activeKbId = await ensureActiveKbId();
                }
            } catch {
                activeKbId = await ensureActiveKbId();
            }

            const newChat = await api.post("/api/chat", {
                title: messageText.slice(0, 50),
                knowledge_base_ids: [activeKbId],
            });

            setChatId(newChat.id);
            setPendingMessage(messageText);
        } catch (error) {
            console.error("Failed to create chat:", error);
            if (error instanceof ApiError) {
                toast({ title: "Error", description: error.message, variant: "destructive" });
            }
        } finally {
            setIsCreating(false);
        }
    };

    const handleSubmit = async (e: React.FormEvent<HTMLFormElement>) => {
        e.preventDefault();
        const messageText = input.trim();
        if (!messageText && !pdfFile) return;

        const finalMessageText = messageText || "Please review the attached document.";

        if (!chatId) {
            createChatAndSend(finalMessageText);
        } else {
            append({ role: "user", content: finalMessageText });
            setInput("");
        }
    };

    const scrollToBottom = () => {
        messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
    };

    // PDF upload handlers
    const handlePdfUpload = useCallback((file: File) => {
        // Clean up previous URL
        if (pdfUrl) URL.revokeObjectURL(pdfUrl);

        const url = URL.createObjectURL(file);
        setPdfUrl(url);
        setPdfFileName(file.name);
        setPdfFile(file);
    }, [pdfUrl]);

    const handlePdfClose = useCallback(() => {
        if (pdfUrl) URL.revokeObjectURL(pdfUrl);
        setPdfUrl(null);
        setPdfFileName(null);
        setPdfFile(null);
    }, [pdfUrl]);

    const handleAttachClick = () => {
        fileInputRef.current?.click();
    };

    const handleClearChat = () => {
        setChatId(null);
        setMessages([]);
        handlePdfClose();
    };

    const handleFileInputChange = async (e: React.ChangeEvent<HTMLInputElement>) => {
        const file = e.target.files?.[0];
        if (!file || file.type !== "application/pdf") {
            e.target.value = "";
            return;
        }

        setIsUploadingPdf(true);
        try {
            let targetKbId: number;
            if (chatId) {
                const chatDetails: ChatData = await api.get(`/api/chat/${chatId}`);
                targetKbId = chatDetails.knowledge_base_ids[0];
            } else {
                targetKbId = await ensureActiveKbId();
            }

            const formData = new FormData();
            formData.append("file", file);

            await api.post(`/api/knowledge-base/${targetKbId}/documents`, formData);

            // Upload successful, show the preview
            handlePdfUpload(file);
            toast({ title: "Success", description: "Document analyzed successfully! You can now ask questions about it." });
        } catch (err: any) {
            console.error("Failed to upload PDF:", err);
            toast({
                title: "Upload Error",
                description: err.message || "Failed to upload the document to the knowledge base.",
                variant: "destructive"
            });
        } finally {
            setIsUploadingPdf(false);
            e.target.value = "";
        }
    };

    const markdownParse = (text: string) => {
        return text
            .replace(/\[\[([cC])itation/g, "[citation")
            .replace(/[cC]itation:(\d+)]]/g, "citation:$1]")
            .replace(/\[\[([cC]itation:\d+)]](?!])/g, `[$1]`)
            .replace(/\[[cC]itation:(\d+)]/g, "[citation]($1)");
    };

    const processedMessages = useMemo(() => {
        return messages.map((message) => {
            if (message.role !== "assistant" || !message.content) return message;

            try {
                if (!message.content.includes("__LLM_RESPONSE__")) {
                    return { ...message, content: markdownParse(message.content) };
                }

                const [base64Part, responseText] = message.content.split("__LLM_RESPONSE__");
                const contextData = base64Part
                    ? (JSON.parse(atob(base64Part.trim())) as {
                        context: Array<{ page_content: string; metadata: Record<string, any> }>;
                    })
                    : null;

                const citations: Citation[] =
                    contextData?.context.map((c, i) => ({
                        id: i + 1,
                        text: c.page_content,
                        metadata: c.metadata,
                    })) || [];

                return { ...message, content: markdownParse(responseText || ""), citations };
            } catch (e) {
                console.error("Failed to process message:", e);
                return message;
            }
        });
    }, [messages]);

    // Chat panel (used in both layouts)
    const chatPanel = (
        <div className="flex flex-col h-screen relative bg-card shadow-inner">
            {/* Header */}
            <div className="h-14 flex items-center justify-between px-4 border-b bg-background/50 backdrop-blur shrink-0 z-20">
                <span className="font-semibold text-foreground flex items-center gap-2">
                    <MessageSquare className="h-4 w-4 text-primary" />
                    RAG Chat
                </span>
                <button
                    onClick={handleClearChat}
                    className="p-2 rounded-md hover:bg-destructive/10 text-muted-foreground hover:text-destructive transition-colors flex items-center gap-1.5 text-xs font-medium"
                    title="Clear Chat History"
                >
                    <Trash2 className="h-4 w-4" />
                    <span className="hidden sm:inline">Clear Chat</span>
                </button>
            </div>

            {/* Messages */}
            <div className="flex-1 overflow-y-auto p-4 sm:p-6 space-y-4">
                {processedMessages.length === 0 && !isLoading && (
                    <div className="flex flex-col items-center justify-center h-full text-center">
                        <MessageSquare className="h-12 w-12 text-muted-foreground/40 mb-4" />
                        <h2 className="text-xl font-semibold text-foreground mb-2">Ready to Chat</h2>
                        <p className="text-muted-foreground text-sm max-w-md">
                            Type a message below or attach a PDF document to start chatting with your knowledge base.
                        </p>
                    </div>
                )}

                {processedMessages.map((message) =>
                    message.role === "assistant" ? (
                        <div key={message.id} className="flex justify-start items-start space-x-3">
                            <div className="w-8 h-8 flex-shrink-0 flex items-center justify-center">
                                <img src="/logo.png" className="h-8 w-8 rounded-full" alt="bot" />
                            </div>
                            <div className="rounded-lg px-4 py-2 text-accent-foreground min-w-0">
                                <Answer markdown={message.content} citations={message.citations} />
                            </div>
                        </div>
                    ) : (
                        <div key={message.id} className="flex justify-end items-start space-x-3">
                            <div className="rounded-lg px-4 py-2 bg-primary text-primary-foreground">
                                {message.content}
                            </div>
                            <div className="w-8 h-8 flex-shrink-0 rounded-full bg-primary flex items-center justify-center">
                                <User className="h-5 w-5 text-primary-foreground" />
                            </div>
                        </div>
                    )
                )}

                {(isLoading || isCreating) &&
                    processedMessages[processedMessages.length - 1]?.role !== "assistant" && (
                        <div className="flex justify-start">
                            <div className="rounded-lg px-4 py-2 text-accent-foreground ml-11">
                                <div className="flex items-center space-x-1">
                                    <div className="w-2 h-2 rounded-full bg-primary animate-bounce" />
                                    <div className="w-2 h-2 rounded-full bg-primary animate-bounce [animation-delay:0.2s]" />
                                    <div className="w-2 h-2 rounded-full bg-primary animate-bounce [animation-delay:0.4s]" />
                                </div>
                            </div>
                        </div>
                    )}
                <div ref={messagesEndRef} />
            </div>

            {/* Input */}
            <form
                id="chat-form"
                onSubmit={handleSubmit}
                className="border-t p-4 flex items-center space-x-3 bg-background shrink-0"
            >
                {/* Hidden file input */}
                <input
                    ref={fileInputRef}
                    type="file"
                    accept="application/pdf"
                    onChange={handleFileInputChange}
                    className="hidden"
                />

                {/* Attach PDF button */}
                <button
                    type="button"
                    onClick={handleAttachClick}
                    disabled={isUploadingPdf}
                    className="inline-flex items-center justify-center rounded-full text-sm font-medium transition-colors hover:bg-muted h-11 w-11 flex-shrink-0 text-muted-foreground hover:text-foreground disabled:opacity-50 disabled:pointer-events-none"
                    title="Attach PDF"
                >
                    <Paperclip className="h-5 w-5" />
                </button>

                <input
                    value={input}
                    onChange={handleInputChange}
                    placeholder={isUploadingPdf ? "Processing document..." : "Type your message..."}
                    disabled={isUploadingPdf || isLoading}
                    className="flex-1 min-w-0 h-11 rounded-full border border-input bg-background px-5 py-2 text-sm ring-offset-background placeholder:text-muted-foreground focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2 disabled:opacity-50 disabled:cursor-not-allowed"
                />
                <button
                    type="submit"
                    disabled={isLoading || isCreating || isUploadingPdf || !input.trim()}
                    className="inline-flex items-center justify-center rounded-full text-sm font-medium transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2 disabled:pointer-events-none disabled:opacity-50 bg-primary text-primary-foreground hover:bg-primary/90 h-11 w-11 flex-shrink-0"
                >
                    <Send className="h-4 w-4" />
                </button>
            </form>
        </div>
    );

    return (
        <DashboardLayout>
            {/* Full-screen Loading Modal for PDF Upload */}
            {isUploadingPdf && (
                <div className="fixed inset-0 z-[100] flex items-center justify-center bg-background/80 backdrop-blur-sm transition-all duration-300">
                    <div className="bg-background max-w-md w-full p-8 rounded-2xl shadow-2xl border flex flex-col items-center space-y-6 animate-in zoom-in-95 fade-in duration-200">
                        <div className="relative flex items-center justify-center">
                            <div className="absolute inset-0 bg-primary/20 rounded-full blur-xl animate-pulse" />
                            <div className="h-16 w-16 border-4 border-muted border-t-primary rounded-full animate-spin relative z-10" />
                            <FileText className="h-6 w-6 text-primary absolute z-10 animate-pulse" />
                        </div>
                        <div className="text-center space-y-2">
                            <h3 className="text-xl font-bold tracking-tight text-foreground">Processing Document</h3>
                            <p className="text-sm text-muted-foreground">
                                We're extracting text and building an AI search index. This usually takes a few seconds...
                            </p>
                        </div>
                    </div>
                </div>
            )}

            {pdfUrl ? (
                /* Split view: PDF left + Chat right */
                <div className="flex w-full h-screen overflow-hidden">
                    {/* PDF Viewer — takes remaining space */}
                    <div className="flex-1 min-w-0 border-r bg-muted/20">
                        <PdfViewer
                            pdfUrl={pdfUrl}
                            fileName={pdfFileName}
                            onFileUpload={handlePdfUpload}
                            onClose={handlePdfClose}
                        />
                    </div>
                    {/* Chat panel — takes up 40% to 50% of the screen depending on size */}
                    <div className="w-[45%] min-w-[400px] xl:w-[40%] flex-shrink-0 border-l shadow-xl z-10 bg-background">
                        {chatPanel}
                    </div>
                </div>
            ) : (
                /* Full width chat (no PDF) */
                <div className="w-full h-full overflow-hidden">
                    {chatPanel}
                </div>
            )}
        </DashboardLayout>
    );
}

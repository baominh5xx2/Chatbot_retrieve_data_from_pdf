"use client";

import { ReactNode } from "react";

export default function DashboardLayout({
    children,
}: {
    children: ReactNode;
}) {
    return (
        <div className="min-h-screen bg-background w-full">
            <main className="w-full h-full flex flex-col items-center">
                {children}
            </main>
        </div>
    );
}

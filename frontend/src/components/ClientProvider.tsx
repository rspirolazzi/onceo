'use client";'
import Provider from "@/app/providers";
import { ReactNode } from "react";

interface ClientProviderProps {
    children: ReactNode;
}

const ClientProvider: React.FC<ClientProviderProps> = ({ children }) => {
    return <Provider>{children}</Provider>;
};

export default ClientProvider;
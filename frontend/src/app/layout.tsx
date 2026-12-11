"use client";

import moment from "moment";
import 'moment/locale/es-mx';
import { Archivo } from "next/font/google";
import { Container } from "react-bootstrap";
import "./global.scss";
import { usePathname } from "next/navigation";
import Header from "@/components/Header";
import Footer from "@/components/Footer";
import ClientProvider from "@/components/ClientProvider";
import AcceptanceGate from "@/components/AcceptanceGate";
moment.locale("es");

const archivo = Archivo({
  variable: "--font-archivo",
  subsets: ["latin"],
  axes: ["wdth"],
});

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  const esPortada = usePathname() === "/";

  return (
    <html lang="es" className={archivo.variable}>
      <head>
        <title>Onceo</title>
        <meta name="description" content="Fútbol de fantasía de la liga argentina" />
      </head>
      <body>
        <ClientProvider>
          <AcceptanceGate />
          <Container className="flex-grow-1">
            <Header />
            {esPortada ? children : <main className="interior">{children}</main>}
          </Container>
          <Footer />
        </ClientProvider>
      </body>
    </html>
  );
}

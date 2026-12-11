import NextAuth, { AuthOptions } from "next-auth";
import { getAuthProviders } from "@/lib/authProviders";
import { jwtCallback, sessionCallback } from "@/lib/session";

const authOptions: AuthOptions = {
    providers: getAuthProviders(),
    session: {
        strategy: "jwt",
        maxAge: 30 * 24 * 60 * 60, // 30 días
        updateAge: 24 * 60 * 60,
    },
    secret: process.env.NEXTAUTH_SECRET,
    callbacks: {
        // Signing in with Google saves nothing: the account is created by the registration form
        signIn: () => true,
        jwt: (args) => jwtCallback(args),
        session: sessionCallback,
    },
};

const handler = NextAuth(authOptions);
export { handler as GET, handler as POST };

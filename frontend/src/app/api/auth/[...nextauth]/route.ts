import NextAuth, { AuthOptions } from "next-auth";
import GoogleProvider from "next-auth/providers/google";
//import FacebookProvider from "next-auth/providers/facebook";
import { apiBackend } from "@/lib/backend";
import jwt from "jsonwebtoken"; // Importa jwt para firmar el token

const generateToken = (user: {
    email: string;
    id: string;
    _id: string | undefined
}): string => jwt.sign(
    { ...user },
    process.env.NEXTAUTH_SECRET as string,
    { expiresIn: "24h" }
);

const authOptions: AuthOptions = {
    // Configure one or more authentication providers
    providers: [
        GoogleProvider({
            clientId: process.env.GOOGLE_CLIENT_ID as string,
            clientSecret: process.env.GOOGLE_CLIENT_SECRET as string,
        }),
    ],
    session: {
        strategy: "jwt", // Usa JWT para manejar la sesión
        maxAge: 30 * 24 * 60 * 60, // 30 días
        updateAge: 24 * 60 * 60, // Actualiza la sesión cada 24 horas
    },
    secret: process.env.NEXTAUTH_SECRET,
    callbacks: {
        async signIn({ user, account, profile, email, credentials }) {
            console.log("SignIn Callback:", { user, account, profile, email, credentials });
            const data: any = {
                email: user.email,
                name: user.name,
                id: user.id,
                image: user.image,
                provider: account.provider,
            };
            // Genera un token firmado
            const token = generateToken({
                email: user.email as string,
                id: user.id as string,
                _id: undefined
            });

            // Llama a tu API para sincronizar el usuario

            try {
                const res = await apiBackend.request({
                    method: 'post',
                    url: `/users/oauth`,
                    data: data,
                    headers: {
                        Authorization: `Bearer ${token}`, // Envía el token en el encabezado
                    },
                });

                // Extrae el _id del resultado de la API y agrégalo al objeto user
                if (res.data?.user && res.data?.user._id) {
                    user._id = res.data?.user._id;
                }

                console.log("User synced with API:", res.data, user);
            } catch (error) {

                console.error("Error syncing user with API:", error);
                return false; // Rechaza el inicio de sesión si falla la sincronización
            }

            return true; // Permite el inicio de sesión
        },
        async jwt({ token, user, account }) {
            // Agrega información adicional al token JWT

            if (user) {
                token.id = user.id;
                token.email = user.email;
                token.name = user.name;
                token.image = user.image;

                // Incluye el _id del usuario si está disponible
                if (user._id) {
                    token._id = user._id;
                }
                // Genera un token firmado y lo agrega al JWT
                token.jwt = generateToken({
                    email: user.email as string,
                    id: user.id as string,
                    _id: user._id
                });
            }
            return token;
        },
        async session({ session, token }) {
            // Agrega información del token a la sesión

            session.user = {
                id: token.id,
                email: token.email,
                name: token.name,
                image: token.image,
                jwt: token.jwt, // Agrega el token JWT a la sesión
                _id: token._id, // Agrega el _id del usuario a la sesión
            };
            return session;
        },
        /*async redirect({ url, baseUrl }) {

            // Redirige al usuario a la página principal después de iniciar sesión
            return url.startsWith(baseUrl) ? url : baseUrl;
        },*/
    },
    events: {
        async signOut({ session }) {

            let headers: any = {}
            if (session?.user?.jwt) {
                const token = session?.user?.jwt
                headers = {
                    Authorization: `Bearer ${token}`, // Envía el token en el encabezado
                }
            }
            // Llama a tu API backend para manejar el logout
            try {
                await apiBackend.request({
                    method: 'delete',
                    url: `/users/oauth`,
                    headers: {
                        ...headers,
                    },
                });
                console.log("User logged out and API notified:", session?.user);
            } catch (error) {
                console.error("Error notifying backend on logout:", error);
            }
        },
    },
};

const handler = NextAuth(authOptions);
export { handler as GET, handler as POST };

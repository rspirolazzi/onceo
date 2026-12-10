export type Team = {
    _id: string; // MongoDB ObjectId as a string
    id: number;
    name: string;
    code: string;
    country: string;
    founded: number;
    national: boolean;
    logo: string;
    venue: TeamVenue;
};

export type TeamVenue = {
    id: number;
    name: string;
    address: string;
    city: string;
    capacity: number;
    surface: string;
    image: string;
};
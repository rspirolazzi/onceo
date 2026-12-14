export interface MyTeam {
    _id?: string;
    name: string;
    active: boolean;
    /** Total of the team: the sum of what it scored in each match (spec 006). */
    points?: number;
}

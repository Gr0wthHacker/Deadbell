import { serve } from "../env";
export const config = { maxDuration: 30 };
export const GET = (r: Request) => serve(r);
export const POST = (r: Request) => serve(r);
export const OPTIONS = (r: Request) => serve(r);

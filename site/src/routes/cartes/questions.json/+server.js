import { json } from '@sveltejs/kit';
import { lireQuestions } from '#lib/server/donnees.js';

// Questions de chaque thème : couches, lieux rangés par rôle, zones du plan et lectures (registre à valider par T).
export const prerender = true;
export const GET = () => json(lireQuestions());

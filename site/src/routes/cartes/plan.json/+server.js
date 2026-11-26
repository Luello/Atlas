import { json } from '@sveltejs/kit';
import { lirePlan } from '#lib/server/donnees.js';

// Découpage du plan sous la commune (axes, carreaux de 10 km) et nomenclature des zones : demandé avec le fond.
export const prerender = true;
export const GET = () => json(lirePlan());

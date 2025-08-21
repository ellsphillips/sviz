import type { FeatureCollection, Geometry } from 'geojson';
import pageSource from './+page.svelte?raw';
import type { PageLoad } from './$types.js';

export async function load({ fetch }: Parameters<PageLoad>[0]) {
	// Load UK LAD (Local Authority District) boundaries and population data
	return {
		geojson: (await fetch('/data/geo/lad-2024-boundaries.geojson').then((r: Response) =>
			r.json()
		)) as FeatureCollection<
			Geometry,
			{
				LAD24CD: string;
				LAD24NM: string;
				LAD24NMW: string;
				BNG_E: number;
				BNG_N: number;
				LONG: number;
				LAT: number;
				GlobalID: string;
			}
		>,
		population: (await fetch('/data/geo/lad-2024-population.json').then((r: Response) =>
			r.json()
		)) as {
			lad_code: string;
			population: number;
		}[],
		meta: {
			pageSource,
			supportedContexts: ['svg', 'canvas']
		}
	};
}

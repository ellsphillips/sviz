import type { Topology } from 'topojson-specification';
import pageSource from './+page.svelte?raw';

export async function load({ fetch }) {
	return {
		geojson: (await fetch('/data/geo/lad-2024-boundaries.geojson').then((r) =>
			r.json()
		)) as Topology,
		series: await fetch('/data/geo/lad-2024-population.json').then((r) => r.json()),
		meta: pageSource
	};
}

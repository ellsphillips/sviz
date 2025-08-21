import pageSource from './+page.svelte?raw';
import type { Topology } from 'topojson-specification';

export async function load({ fetch }) {
	return {
		geojson: (await fetch('/data/geo/lad-2024-boundaries.geojson').then((r) =>
			r.json()
		)) as Topology,
		population: await fetch('/data/geo/lad-2024-population.json').then((r) => r.json()),
		breaks: [
			{
				label: 'Severely deprived',
				start: 15,
				end: 16
			},
			{
				label: 'Deprived',
				start: 16,
				end: 18.5
			},
			{
				label: 'Normal',
				start: 18.5,
				end: 25
			},
			{
				label: 'Moderately affluent',
				start: 25,
				end: 30
			},
			{
				label: 'Affluent',
				start: 30,
				end: 35
			},
			{
				label: 'Greatly affluent',
				start: 35,
				end: 40
			}
		],
		meta: pageSource
	};
}

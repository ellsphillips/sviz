import type { Topology } from 'topojson-specification';
import pageSource from './+page.svelte?raw';

export async function load({ fetch }) {
	return {
		geojsonNUTS1: (await fetch('/data/geo/NUTS1.geojson').then((r) => r.json())) as Topology,
		geojsonNUTS2: (await fetch('/data/geo/NUTS2.geojson').then((r) => r.json())) as Topology,
		geojsonNUTS3: (await fetch('/data/geo/NUTS3.geojson').then((r) => r.json())) as Topology,
		seriesNUTS1: await fetch('/data/geo/nuts1-population.json').then((r) => r.json()),
		seriesNUTS2: await fetch('/data/geo/nuts2-population.json').then((r) => r.json()),
		seriesNUTS3: await fetch('/data/geo/nuts3-population.json').then((r) => r.json()),
		meta: pageSource
	};
}

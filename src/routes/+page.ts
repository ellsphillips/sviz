import { parse } from '@layerstack/utils';
import pageSource from './+page.svelte?raw';

export async function load({ fetch }) {
	return {
		compound: {
			appleTicker: (await fetch('/data/series/apple-ticker.json').then(async (r) =>
				parse(await r.text())
			)) as {
				date: Date;
				open: number;
				high: number;
				low: number;
				close: number;
				adjClose: number;
				volume: number;
			}[]
		},
		meta: pageSource
	};
}

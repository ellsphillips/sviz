import { parse } from '@layerstack/utils';
import pageSource from './+page.svelte?raw';

export async function load({ fetch }) {
	return {
		monthlyMetric: (await fetch('/data/series/monthly-metric.json').then(async (r) =>
			parse(await r.text())
		)) as {
			date: Date;
			value: number;
		}[],
		meta: pageSource
	};
}

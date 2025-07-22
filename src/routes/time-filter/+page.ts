import { parse } from '@layerstack/utils';
import pageSource from './+page.svelte?raw';

export const load = async ({ fetch }) => {
	return {
		energy: (await fetch('/data/series/energy.json').then(async (r) => parse(await r.text()))) as {
			date: Date;
			gas7DayRollingAverage: number;
			gasMonthlyAverage: number;
			electricity7DayRollingAverage: number;
			electricityMonthlyAverage: number;
		}[],
		meta: pageSource
	};
};

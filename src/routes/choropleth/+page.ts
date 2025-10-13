import type { Topology } from 'topojson-specification';
import pageSource from './+page.svelte?raw';

const NUTS_LEVELS = ['NUTS1', 'NUTS2', 'NUTS3'] as const;
const DATASETS = ['affluence', 'welsh-speakers'] as const;

export async function load({ fetch }) {
	// Fetch all geojson files in parallel
	const geojsonPromises = NUTS_LEVELS.map((level) =>
		fetch(`/data/geo/${level}.geojson`).then((r) => r.json() as Promise<Topology>)
	);

	// Fetch all dataset files in parallel
	const datasetPromises = DATASETS.flatMap((dataset) =>
		NUTS_LEVELS.map((level) =>
			fetch(`/data/geo/nuts${level.slice(-1).toLowerCase()}-${dataset}.json`).then((r) => r.json())
		)
	);

	// Wait for all fetches to complete
	const [geojsonData, ...datasetsData] = await Promise.all([
		Promise.all(geojsonPromises),
		...datasetPromises
	]);

	// Build the return object dynamically
	const result: Record<string, unknown> = { meta: pageSource };

	// Add geojson data
	NUTS_LEVELS.forEach((level, i) => {
		result[`geojson${level}`] = geojsonData[i];
	});

	// Add dataset data
	DATASETS.forEach((dataset, datasetIndex) => {
		const camelCaseDataset = dataset === 'welsh-speakers' ? 'welshSpeakers' : dataset;
		NUTS_LEVELS.forEach((level, levelIndex) => {
			const index = datasetIndex * NUTS_LEVELS.length + levelIndex;
			result[`${camelCaseDataset}${level}`] = datasetsData[index];
		});
	});

	return result;
}

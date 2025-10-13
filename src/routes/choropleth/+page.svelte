<script lang="ts">
	import Button from '$lib/components/ui/button/button.svelte';
	import * as Card from '$lib/components/ui/card/index.js';
	import * as Chart from '$lib/components/ui/chart/index.js';
	import Choropleth from '$lib/components/viz/choropleth.svelte';
	import Legend from '$lib/components/viz/legend.svelte';
	import { computeBreakpointsWithColors } from '$lib/utils/choropleth.js';
	import { schemeYlGnBu } from 'd3-scale-chromatic';

	let { data } = $props();

	// Compute natural breakpoints and colors from the series data
	const { breaks, colors } = computeBreakpointsWithColors(data.series, {
		valueField: 'population',
		numBreaks: 6, // Match the original number of breaks
		customLabels: [
			'Severely deprived',
			'Deprived',
			'Normal',
			'Moderately affluent',
			'Affluent',
			'Greatly affluent'
		],
		colorScheme: schemeYlGnBu[6] // Ensure we have 6 colors
	});

	// State for hover interactions
	let hoveredValue = $state<number | null>(null);
	let isHovering = $state(false);

	// Always provide a marker value, but control visibility separately
	let manualMarker = $state(breaks[Math.floor(breaks.length / 2)]?.end - breaks.length || 0);
	const marker = $derived(hoveredValue ?? manualMarker);
	const showMarker = $derived(isHovering);

	function generateRandomLegendNumber() {
		const min = breaks[0].start;
		const max = breaks[breaks.length - 1].end;
		manualMarker = Math.floor(Math.random() * (max - min + 1)) + min;
		hoveredValue = manualMarker;
		// Temporarily show the manual marker
		isHovering = true;
		// Hide it after a delay
		setTimeout(() => {
			if (hoveredValue === manualMarker) {
				isHovering = false;
				hoveredValue = null;
			}
		}, 2000);
	}

	function handleHover(value: number | null) {
		hoveredValue = value;
		isHovering = value !== null;
	}
</script>

<Card.Root class="gap-0">
	<Card.Header class="flex flex-col items-stretch space-y-0 border-b !p-0 sm:flex-row">
		<div class="flex flex-1 flex-col justify-center gap-1 px-6 py-5 sm:py-6">
			<Card.Title>Index of Multiple Deprivation</Card.Title>
			<Card.Description>
				Deprivation is measured by the percentage of households in the area that are in the bottom
				20% of the income distribution.
			</Card.Description>
		</div>
	</Card.Header>
	<Card.Content class="px-2 sm:p-6">
		<Button class="my-4 cursor-pointer" onclick={() => generateRandomLegendNumber()}>
			Randomise
		</Button>

		<Chart.Container config={{}} class="flex aspect-auto w-full flex-col">
			<Choropleth
				geojson={data.geojson}
				series={data.series}
				config={{
					geojsonIdField: 'LAD24CD',
					geojsonNameField: 'LAD24NM',
					seriesIdField: 'lad_code',
					seriesValueField: 'population',
					colorScheme: colors
				}}
				onHover={handleHover}
			/>

			<Legend {marker} {showMarker} data={breaks} colours={colors} />
		</Chart.Container>
	</Card.Content>
</Card.Root>

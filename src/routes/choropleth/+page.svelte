<script lang="ts">
	import * as Card from '$lib/components/ui/card/index.js';
	import * as Chart from '$lib/components/ui/chart/index.js';
	import * as Select from '$lib/components/ui/select/index.js';
	import Choropleth from '$lib/components/viz/choropleth.svelte';
	import Legend from '$lib/components/viz/legend.svelte';
	import { computeBreakpointsWithColors } from '$lib/utils/choropleth.js';
	import { schemeYlGnBu } from 'd3-scale-chromatic';

	let { data } = $props();

	type GeographicLevel = 'NUTS1' | 'NUTS2' | 'NUTS3';

	let selectedLevel = $state<GeographicLevel>('NUTS1');

	const selectedData = $derived(
		{
			NUTS1: { geojson: data.geojsonNUTS1, series: data.seriesNUTS1 },
			NUTS2: { geojson: data.geojsonNUTS2, series: data.seriesNUTS2 },
			NUTS3: { geojson: data.geojsonNUTS3, series: data.seriesNUTS3 }
		}[selectedLevel]
	);

	const fieldConfig = $derived({
		geojsonIdField: `nuts${selectedLevel.slice(-1)}18cd`,
		geojsonNameField: `nuts${selectedLevel.slice(-1)}18nm`,
		seriesIdField: 'id'
	});

	const { breaks, colors } = $derived(
		computeBreakpointsWithColors(selectedData.series, {
			valueField: 'population',
			numBreaks: 6,
			customLabels: [
				'Severely deprived',
				'Deprived',
				'Normal',
				'Moderately affluent',
				'Affluent',
				'Greatly affluent'
			],
			colorScheme: schemeYlGnBu[6]
		})
	);

	let hoveredValue = $state<number | null>(null);
	let isHovering = $state(false);

	const marker = $derived(hoveredValue ?? 0);
	const showMarker = $derived(isHovering);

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
		<div class="flex items-center gap-2">
			<label for="geographic-level" class="text-sm font-medium">Geographic Level:</label>
			<Select.Root
				type="single"
				onValueChange={(value: string | undefined) => {
					if (value) selectedLevel = value as GeographicLevel;
				}}
			>
				<Select.Trigger class="w-[280px]">{selectedLevel}</Select.Trigger>
				<Select.Content>
					<Select.Item value="NUTS1">NUTS 1</Select.Item>
					<Select.Item value="NUTS2">NUTS 2</Select.Item>
					<Select.Item value="NUTS3">NUTS 3</Select.Item>
				</Select.Content>
			</Select.Root>
		</div>

		<Chart.Container config={{}} class="flex aspect-auto w-full flex-col">
			<Choropleth
				geojson={selectedData.geojson}
				series={selectedData.series}
				config={{
					...fieldConfig,
					seriesValueField: 'population',
					colorScheme: colors
				}}
				onHover={handleHover}
			/>

			<Legend {marker} {showMarker} data={breaks} colours={colors} />
		</Chart.Container>
	</Card.Content>
</Card.Root>

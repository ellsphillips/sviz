<script lang="ts">
	import * as Card from '$lib/components/ui/card/index.js';
	import * as Chart from '$lib/components/ui/chart/index.js';
	import * as Select from '$lib/components/ui/select/index.js';
	import * as Slider from '$lib/components/ui/slider/index.js';
	import Choropleth from '$lib/components/viz/choropleth.svelte';
	import Legend from '$lib/components/viz/legend.svelte';
	import { computeBreakpointsWithColors } from '$lib/utils/choropleth.js';
	import { schemeYlGnBu } from 'd3-scale-chromatic';

	let { data } = $props();

	type GeographicLevel = 'NUTS1' | 'NUTS2' | 'NUTS3';

	interface TimeseriesData {
		id: string;
		name: string;
		timeseries: { date: string; value: number }[];
	}

	interface DatasetConfig {
		valueField: string;
		dataKey: string;
		labels: string[];
		title: string;
		description: string;
		formatValue: (value: number) => string;
	}

	const DATASET_CONFIGS: Record<string, DatasetConfig> = {
		affluence: {
			valueField: 'affluence',
			dataKey: 'affluence',
			labels: [
				'Severely deprived',
				'Deprived',
				'Normal',
				'Moderately affluent',
				'Affluent',
				'Greatly affluent'
			],
			title: 'Affluence index',
			description:
				'Affluence is measured on a scale from 0-1,000 points, with higher values indicating greater economic prosperity. Values are highest in London and decrease with distance.',
			formatValue: (value: number) => `${Math.round(value).toLocaleString()} pts`
		},
		'welsh-speakers': {
			valueField: 'welshSpeakers',
			dataKey: 'welshSpeakers',
			labels: ['Very low', 'Low', 'Below average', 'Above average', 'High', 'Very high'],
			title: 'Welsh speaking population',
			description:
				'Welsh speakers are shown as a percentage of the population. Values are highest in North/West Wales (Gwynedd region) and decrease with distance.',
			formatValue: (value: number) => `${value.toFixed(0)}%`
		}
	} as const;

	type Dataset = keyof typeof DATASET_CONFIGS;

	let selectedLevel = $state<GeographicLevel>('NUTS1');
	let selectedDataset = $state<Dataset>('affluence');

	const generateMonthlyDates = (startYear: number, endYear: number) => {
		const dates = [];
		for (let year = startYear; year <= endYear; year++) {
			for (let month = 1; month <= 12; month++) {
				dates.push(`${year}-${String(month).padStart(2, '0')}`);
			}
		}
		return dates;
	};

	const availableDates = generateMonthlyDates(2023, 2025);
	let selectedDateIndex = $state(availableDates.length - 1);

	const selectedDate = $derived(availableDates[selectedDateIndex]);

	const datasetConfig = $derived(DATASET_CONFIGS[selectedDataset]);

	const selectedData = $derived.by(() => {
		const geojson = data[`geojson${selectedLevel}` as keyof typeof data];
		const series = data[
			`${datasetConfig.dataKey}${selectedLevel}` as keyof typeof data
		] as TimeseriesData[];

		return { geojson, series };
	});

	const flattenedSeries = $derived.by(() => {
		return selectedData.series.map((area: TimeseriesData) => {
			const dataPoint = area.timeseries.find((t) => t.date === selectedDate);
			return {
				id: area.id,
				name: area.name,
				[datasetConfig.valueField]: dataPoint?.value ?? 0
			};
		});
	});

	const fieldConfig = $derived({
		geojsonIdField: `nuts${selectedLevel.slice(-1)}18cd`,
		geojsonNameField: `nuts${selectedLevel.slice(-1)}18nm`,
		seriesIdField: 'id'
	});

	const globalBreaks = $derived.by(() => {
		const allTimeValues = selectedData.series.flatMap((area: TimeseriesData) =>
			area.timeseries.map((t) => ({
				id: area.id,
				name: area.name,
				[datasetConfig.valueField]: t.value
			}))
		);

		return computeBreakpointsWithColors(allTimeValues, {
			valueField: datasetConfig.valueField,
			numBreaks: 6,
			customLabels: datasetConfig.labels,
			colorScheme: schemeYlGnBu[6]
		});
	});

	const { breaks, colors } = $derived(globalBreaks);

	let hoveredValue = $state<number | null>(null);
	let lastHoveredValue = $state<number>(0);
	let isHovering = $state(false);

	const marker = $derived(hoveredValue ?? lastHoveredValue);
	const showMarker = $derived(isHovering);

	function handleHover(value: number | null) {
		if (value !== null) {
			hoveredValue = value;
			lastHoveredValue = value;
			isHovering = true;
		} else {
			hoveredValue = null;
			isHovering = false;
		}
	}
</script>

<div class="grid grid-cols-1 gap-6 2xl:grid-cols-[320px_1fr]">
	<!-- Left sidebar: Controls -->
	<Card.Root class="h-fit py-6">
		<Card.Header>
			<Card.Title>Visualization Controls</Card.Title>
			<Card.Description>Adjust the geographic level and time period</Card.Description>
		</Card.Header>
		<Card.Content class="space-y-6">
			<div class="space-y-2">
				<label for="dataset-selector" class="text-sm font-medium">Dataset</label>
				<Select.Root
					type="single"
					onValueChange={(value: string | undefined) => {
						if (value) selectedDataset = value as Dataset;
					}}
				>
					<Select.Trigger class="w-full">
						{datasetConfig.title}
					</Select.Trigger>
					<Select.Content>
						{#each Object.entries(DATASET_CONFIGS) as [key, config]}
							<Select.Item value={key}>{config.title}</Select.Item>
						{/each}
					</Select.Content>
				</Select.Root>
			</div>

			<div class="space-y-2">
				<label for="geographic-level" class="text-sm font-medium">Geographic Level</label>
				<Select.Root
					type="single"
					onValueChange={(value: string | undefined) => {
						if (value) selectedLevel = value as GeographicLevel;
					}}
				>
					<Select.Trigger class="w-full">{selectedLevel}</Select.Trigger>
					<Select.Content>
						<Select.Item value="NUTS1">NUTS 1 - Regions (12 areas)</Select.Item>
						<Select.Item value="NUTS2">NUTS 2 - Sub-regions (41 areas)</Select.Item>
						<Select.Item value="NUTS3">NUTS 3 - Local areas (179 areas)</Select.Item>
					</Select.Content>
				</Select.Root>
			</div>

			<div class="space-y-2">
				<div class="flex items-center justify-between">
					<label for="time-slider" class="text-sm font-medium">Time Period</label>
					<span class="font-mono text-sm font-medium">{selectedDate}</span>
				</div>
				<Slider.Root
					type="single"
					bind:value={selectedDateIndex}
					min={0}
					max={availableDates.length - 1}
					step={1}
					class="w-full"
				/>
				<div class="text-muted-foreground flex justify-between text-xs">
					<span>{availableDates[0]}</span>
					<span>{availableDates[availableDates.length - 1]}</span>
				</div>
			</div>
		</Card.Content>
	</Card.Root>

	<!-- Right side: Map -->
	<Card.Root class="gap-0">
		<Card.Header class="flex flex-col items-stretch space-y-0 border-b !p-0 sm:flex-row">
			<div class="flex flex-1 flex-col justify-center gap-1 px-6 py-5 sm:py-6">
				<Card.Title>{datasetConfig.title}</Card.Title>
				<Card.Description>
					{datasetConfig.description}
				</Card.Description>
			</div>
		</Card.Header>
		<Card.Content class="px-2 sm:p-6">
			<Chart.Container config={{}} class="flex aspect-auto w-full flex-col">
				<Choropleth
					geojson={selectedData.geojson}
					series={flattenedSeries}
					config={{
						...fieldConfig,
						seriesValueField: datasetConfig.valueField,
						colorScheme: colors
					}}
					formatValue={datasetConfig.formatValue}
					onHover={handleHover}
				/>

				{#key selectedDataset}
					<Legend
						{marker}
						{showMarker}
						data={breaks}
						colours={colors}
						formatValue={datasetConfig.formatValue}
						tickLabels="all"
						spacing="equidistant"
					/>
				{/key}
			</Chart.Container>
		</Card.Content>
	</Card.Root>
</div>

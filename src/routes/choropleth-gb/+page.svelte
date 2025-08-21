<script lang="ts">
	import { extent, index } from 'd3-array';
	import { scaleQuantile } from 'd3-scale';
	import { schemeYlGnBu } from 'd3-scale-chromatic';
	import { type GeoProjection, geoMercator } from 'd3-geo';
	import { Chart, GeoPath, Layer, Tooltip } from 'layerchart';

	import Legend from '$lib/components/viz/legend.svelte';

	let { data } = $props();

	const geometry = data.geojson;

	const projection = geoMercator as unknown as () => GeoProjection;

	const population = data.population.map((d) => {
		return {
			id: d.lad_code,
			value: d.population
		};
	});

	const populationByCode = index(population, (d) => d.id);

	const enrichedDistrictFeatures = $derived(
		geometry.features.map((feature) => {
			return {
				...feature,
				properties: {
					...feature.properties,
					data: populationByCode.get(feature.properties.LAD24CD)
				}
			};
		})
	);

	const colorScale = $derived(
		scaleQuantile<string, string>()
			.domain(population.map((d) => d.value))
			.range(schemeYlGnBu[5])
	);

	const dataExtent = $derived(extent(population.map((d) => d.value)));

	const breaks = $derived.by(() => {
		const quantiles = colorScale.quantiles();
		const [min, max] = dataExtent;
		if (min === undefined || max === undefined) return [];
		const breakValues = [min, ...quantiles, max];

		return breakValues.slice(0, -1).map((d, i) => {
			return {
				label: d.toString(),
				start: d,
				end: breakValues[i + 1]
			};
		});
	});

	let marker = $state<number | null>(null);
</script>

<div class="relative h-[800px] overflow-hidden">
	<Chart
		geo={{
			projection,
			fitGeojson: geometry
		}}
		transform={{
			mode: 'canvas',
			initialScrollMode: 'scale'
		}}
		padding={{ top: 60 }}
		tooltip={{ raiseTarget: true }}
	>
		{#snippet children({ context })}
			{@const strokeWidth = 1 / context.transform.scale}

			<Layer type="svg">
				{#each enrichedDistrictFeatures as feature}
					<GeoPath
						geojson={feature}
						fill={colorScale(feature.properties.data?.value ?? 0)}
						class="stroke-white stroke-[0.5] hover:stroke-black hover:stroke-[1.5]"
						{strokeWidth}
						tooltipContext={context.tooltip}
						onmouseenter={() => {
							marker = feature.properties.data?.value ?? null;
						}}
						onmouseleave={() => {
							marker = null;
						}}
					/>
				{/each}
			</Layer>

			<Tooltip.Root class="bg-white p-4 shadow-lg">
				{#snippet children({ data })}
					{@const d = populationByCode.get(data.properties.LAD24CD)}
					<Tooltip.Header>
						{data.properties.LAD24NM}
					</Tooltip.Header>
					<Tooltip.List class="flex flex-col gap-2">
						<Tooltip.Item label="LAD Code" value={data.properties.LAD24CD} valueAlign="right" />
						<Tooltip.Item
							label="Total Population"
							value={d?.value}
							format="integer"
							valueAlign="right"
						/>
					</Tooltip.List>
				{/snippet}
			</Tooltip.Root>
		{/snippet}
	</Chart>
</div>

<Legend class="mx-auto w-lg" {marker} data={breaks} colours={schemeYlGnBu[5] as string[]} />

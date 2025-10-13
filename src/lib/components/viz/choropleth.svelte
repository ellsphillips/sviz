<script lang="ts">
	import { index } from 'd3-array';
	import { geoMercator, type GeoProjection } from 'd3-geo';
	import { scaleQuantile } from 'd3-scale';
	import { schemeBlues } from 'd3-scale-chromatic';
	import { Chart, GeoPath, Layer, Tooltip } from 'layerchart';

	interface ChoroplethProps {
		geojson: any;
		series: any[];
		config?: {
			geojsonIdField?: string;
			geojsonNameField?: string;
			seriesIdField?: string;
			seriesValueField?: string;
			colorScheme?: readonly string[];
			projection?: () => GeoProjection;
			height?: string;
			strokeClass?: string;
			hoverStrokeClass?: string;
		};
		onHover?: (value: number | null) => void;
	}

	let { geojson, series, config = {}, onHover }: ChoroplethProps = $props();

	const {
		geojsonIdField = 'LAD24CD',
		geojsonNameField = 'LAD24NM',
		seriesIdField = 'lad_code',
		seriesValueField = 'population',
		colorScheme = schemeBlues[9],
		projection = geoMercator as unknown as () => GeoProjection,
		height = 'h-[800px]',
		strokeClass = 'stroke-black/15 hover:stroke-black hover:stroke-2',
		hoverStrokeClass = 'pointer-events-none fill-none stroke-black/15'
	} = config;

	const processedSeries = series.map((d: any) => {
		return {
			id: d[seriesIdField],
			value: +d[seriesValueField]
		};
	});

	const seriesById = index(processedSeries, (d: any) => d.id);

	const enrichedFeatures = $derived(
		geojson.features.map((feature: any) => {
			return {
				...feature,
				properties: {
					...feature.properties,
					data: seriesById.get(feature.properties[geojsonIdField])
				}
			};
		})
	);

	const colorScale = $derived(
		scaleQuantile<string, string>()
			.domain(processedSeries.map((d: any) => d.value))
			.range(colorScheme)
	);
</script>

<div class="{height} w-full overflow-hidden">
	<Chart
		geo={{
			projection,
			fitGeojson: geojson
		}}
		transform={{
			mode: 'none',
			initialScrollMode: 'none',
			draggable: false
		}}
		padding={{ top: 60 }}
		tooltip={{ raiseTarget: true }}
	>
		{#snippet children({ context })}
			{@const strokeWidth = 1 / context.transform.scale}

			<Layer type="svg">
				{#each enrichedFeatures as feature}
					<GeoPath
						geojson={feature}
						fill={colorScale(feature.properties.data?.value ?? 0)}
						class={strokeClass}
						{strokeWidth}
						tooltipContext={context.tooltip}
						onmouseenter={() => {
							onHover?.(feature.properties.data?.value ?? null);
						}}
						onmouseleave={() => {
							onHover?.(null);
						}}
					/>
				{/each}

				<GeoPath {geojson} class={hoverStrokeClass} {strokeWidth} />
			</Layer>

			<Tooltip.Root variant="none">
				{#snippet children({ data })}
					{@const d = seriesById.get(data.properties[geojsonIdField])}
					<div
						class="border-border/50 bg-background grid min-w-[9rem] items-start gap-1.5 rounded-lg border px-2.5 py-1.5 text-xs shadow-xl"
					>
						<div class="font-medium">
							{data.properties[geojsonNameField]}
						</div>
						<div class="grid gap-1.5">
							<div class="flex w-full flex-wrap items-center gap-2">
								{#if d?.value !== undefined}
									<div
										class="size-2.5 shrink-0 rounded-[2px]"
										style="background-color: {colorScale(d.value)};"
									></div>
								{/if}
								<div class="flex flex-1 shrink-0 items-center gap-6 leading-none">
									<div class="grid min-w-0 flex-1 gap-1.5">
										<span class="text-muted-foreground max-w-xs truncate">
											{seriesValueField.charAt(0).toUpperCase() + seriesValueField.slice(1)}
										</span>
									</div>
									{#if d?.value !== undefined}
										<span class="text-foreground flex-shrink-0 font-mono font-medium tabular-nums">
											{d.value.toLocaleString()}
										</span>
									{/if}
								</div>
							</div>
						</div>
					</div>
				{/snippet}
			</Tooltip.Root>
		{/snippet}
	</Chart>
</div>

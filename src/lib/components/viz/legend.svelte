<script lang="ts">
	import * as ChartUI from '$lib/components/ui/chart/index.js';
	import { cn } from '$lib/utils/cn';
	import { Axis, Bar, BarChart, Group, Layer, Polygon, Text } from 'layerchart';
	import { quadOut } from 'svelte/easing';

	interface Props {
		data: {
			label: string;
			start: number;
			end: number;
		}[];
		colours?: readonly string[];
		marker?: number | null;
		showMarker?: boolean;
		class?: string;
		formatValue?: (value: number) => string;
		tickLabels?: 'none' | 'extents' | 'all';
		spacing?: 'natural' | 'equidistant';
	}

	let {
		data,
		colours = [
			'var(--color-red-500)',
			'var(--color-orange-500)',
			'var(--color-yellow-500)',
			'var(--color-teal-500)',
			'var(--color-blue-400)',
			'var(--color-blue-500)'
		],
		marker = null,
		showMarker = true,
		class: className,
		formatValue = (value: number) => value.toLocaleString(),
		tickLabels = 'all',
		spacing = 'equidistant'
	}: Props = $props();

	// Prepare data based on spacing mode
	const chartData = $derived(
		spacing === 'equidistant'
			? data.map((d, i) => ({
					...d,
					linearStart: i,
					linearEnd: i + 1
				}))
			: data
	);

	const xFields = $derived(
		spacing === 'equidistant' ? ['linearStart', 'linearEnd'] : ['start', 'end']
	);

	// Create mapping from actual values to linear positions
	const allTicks = $derived([...data.map((d) => d.start), data[data.length - 1].end]);
	const uniqueTicks = $derived([...new Set(allTicks)]);

	// Create tick data based on spacing mode
	const tickData = $derived(
		spacing === 'equidistant'
			? uniqueTicks.map((actualValue) => {
					const linearPos = data.findIndex((d) => d.start <= actualValue && actualValue <= d.end);
					const offset =
						linearPos >= 0
							? (actualValue - data[linearPos].start) /
								(data[linearPos].end - data[linearPos].start)
							: 0;
					return {
						position: linearPos + offset,
						actualValue
					};
				})
			: uniqueTicks.map((value) => ({ position: value, actualValue: value }))
	);

	// Calculate marker position based on spacing mode
	const markerPosition = $derived.by(() => {
		if (marker === null) return null;
		if (spacing === 'natural') return marker;

		const linearPos = data.findIndex((d) => d.start <= marker && marker <= d.end);
		const offset =
			linearPos >= 0
				? (marker - data[linearPos].start) / (data[linearPos].end - data[linearPos].start)
				: 0;
		return linearPos + offset;
	});
</script>

<div class={cn('h-[46px] w-full', className)}>
	<BarChart
		data={chartData}
		x={xFields}
		y={(_) => 1}
		xBaseline={undefined}
		xNice={false}
		c="label"
		cRange={colours}
		bandPadding={0}
		padding={{ top: 12, bottom: 12 }}
		orientation="horizontal"
		grid={false}
		props={{
			bars: {
				radius: 0,
				class: 'stroke-none'
			},
			tooltip: {
				context: { mode: 'bounds' }
			}
		}}
		renderContext="svg"
	>
		{#snippet marks({ context })}
			{#each chartData as d, i}
				<Bar
					data={d}
					fill={context.cGet(d)}
					radius={context.height / 4}
					rounded={i === 0 ? 'left' : i === chartData.length - 1 ? 'right' : 'none'}
					strokeWidth={1}
				/>
			{/each}
		{/snippet}

		{#snippet axis()}
			<Axis
				placement="bottom"
				tickLength={0}
				ticks={tickData.map((t) => t.position)}
				format={(value) => {
					const tick = tickData.find((t) => t.position === value);
					return tick ? formatValue(tick.actualValue) : '';
				}}
			>
				{#snippet tickLabel({ props, index })}
					{@const isFirst = index === 0}
					{@const isLast = index === tickData.length - 1}
					{@const textAnchor = isFirst ? 'start' : isLast ? 'end' : 'middle'}
					{@const shouldShow =
						tickLabels === 'all' || (tickLabels === 'extents' && (isFirst || isLast))}
					{#if shouldShow}
						<Text {...props} {textAnchor} y={+props.y! + 6} />
					{/if}
				{/snippet}
			</Axis>
		{/snippet}

		{#snippet aboveMarks({ context })}
			{#if markerPosition !== null}
				<Layer type="svg">
					<Group
						x={context.xScale(markerPosition)}
						y={-1}
						motion={{
							type: 'tween',
							duration: 50,
							easing: quadOut
						}}
					>
						{@const size = 44}
						<Polygon
							cx={context.width / 2}
							cy={30}
							points={[
								{ x: -size / 8, y: -size / 3 },
								{ x: size / 8, y: -size / 3 },
								{ x: size / 8, y: size / 3 },
								{ x: -size / 8, y: size / 3 }
							]}
							cornerRadius={4}
							class="fill-white stroke-black stroke-1 transition-opacity duration-100 dark:fill-white dark:stroke-black"
							style="opacity: {showMarker ? 1 : 0}"
						/>
					</Group>
				</Layer>
			{/if}
		{/snippet}

		{#snippet tooltip({ context })}
			<ChartUI.Tooltip label={context.tooltip.data?.label} />
		{/snippet}
	</BarChart>
</div>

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
		tickLabels = 'all'
	}: Props = $props();
</script>

<div class={cn('h-[46px] w-full', className)}>
	<BarChart
		{data}
		x={['start', 'end']}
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
			{#each data as d, i}
				<Bar
					data={d}
					fill={context.cGet(d)}
					radius={context.height / 4}
					rounded={i === 0 ? 'left' : i === data.length - 1 ? 'right' : 'none'}
					strokeWidth={1}
				/>
			{/each}
		{/snippet}

		{#snippet axis()}
			{@const allTicks = [...data.map((d) => d.start), data[data.length - 1].end]}
			{@const uniqueTicks = [...new Set(allTicks)]}
			<Axis placement="bottom" tickLength={0} ticks={uniqueTicks} format={formatValue}>
				{#snippet tickLabel({ props, index })}
					{@const isFirst = index === 0}
					{@const isLast = index === uniqueTicks.length - 1}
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
			{#if marker !== null}
				<Layer type="svg">
					<Group
						x={context.xScale(marker)}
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

<script lang="ts">
	import { cn } from '$lib/utils/cn';
	import { Axis, BarChart, Text, Polygon, Bar, Layer, Group } from 'layerchart';
	import { quadOut } from 'svelte/easing';
	import * as Chart from '$lib/components/ui/chart/index.js';

	interface Props {
		data: {
			label: string;
			start: number;
			end: number;
		}[];
		colours?: string[];
		marker?: number | null;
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
		marker = null
	}: Props = $props();
</script>

<div class={cn('w-full rounded-sm border p-4', `h-[80px]`)}>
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

		{#snippet axis({ context })}
			<Axis placement="bottom" tickLength={0} ticks={[15, 16, 18.5, 25, 30, 35, 40]}>
				{#snippet tickLabel({ props })}
					<Text {...props} textAnchor={props.value === '40' ? 'end' : 'start'} />
				{/snippet}
			</Axis>
		{/snippet}

		{#snippet aboveMarks({ context })}
			{#if marker}
				<Layer type="svg">
					<Group
						x={context.xScale(marker)}
						y={-1}
						motion={{
							type: 'tween',
							duration: 100,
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
							class="fill-white stroke-black stroke-1 dark:fill-white dark:stroke-black"
						/>
					</Group>
				</Layer>
			{/if}
		{/snippet}

		{#snippet tooltip({ context })}
			<Chart.Tooltip label={context.tooltip.data?.label} />
		{/snippet}
	</BarChart>
</div>

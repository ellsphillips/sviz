<script>
	import CompoundChartStock from '$lib/components/viz/compound-chart-stock.svelte';

	const { data } = $props();
</script>

<div
	class="my-24 flex flex-col overflow-hidden rounded-xl border bg-white shadow transition-all duration-200 ease-in-out hover:z-30"
>
	<div class="relative z-10 [&>div]:rounded-none [&>div]:border-none [&>div]:shadow-none">
		<CompoundChartStock data={data.compound} />
	</div>
</div>

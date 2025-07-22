<script lang="ts">
	import CompoundChartStock from '$lib/components/viz/compound-chart-stock.svelte';

	const { data } = $props();
</script>

<CompoundChartStock {data} />

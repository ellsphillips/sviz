<script lang="ts">
	import * as Sidebar from '$lib/components/ui/sidebar/index.js';

	let { items }: { items: { title: string; url: string; isActive?: boolean }[] } = $props();
</script>

<Sidebar.Menu>
	<Sidebar.GroupLabel>Get Started</Sidebar.GroupLabel>
	{#each items as item (item.title)}
		<Sidebar.MenuItem>
			<Sidebar.MenuButton isActive={item.isActive}>
				{#snippet child({ props })}
					<a href={item.url} {...props}>
						<span>{item.title}</span>
					</a>
				{/snippet}
			</Sidebar.MenuButton>
		</Sidebar.MenuItem>
	{/each}
</Sidebar.Menu>

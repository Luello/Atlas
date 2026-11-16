<script>
	// Marque de provenance posée devant une source : statistique publique, registre, déclaration, document local,
	// contribution libre ou règle de droit (voir provenance.js).
	import { COURTS, explication } from '../provenance.js';

	let { famille, familles = {} } = $props();
</script>

{#if famille}<span class="prov-marque prov-marque--{famille}" title={explication(familles, famille)}>{COURTS[famille] ?? famille}</span>{/if}

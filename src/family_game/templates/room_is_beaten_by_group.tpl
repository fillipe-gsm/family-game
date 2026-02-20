% rebase('base.tpl', title=title)
<header class="header">
	<a href="{{url('group', group_id=group.id)}}"
	   class="icon-container header__group"
	   style="color: {{ group.color }}"
	>
		<span class="icon icon-group"></span>
		{{ group.name }}
	</a>
	<div class="icon-container">{{ room.name }}</div>
	<div class="icon-container">
		<span class="icon icon-score"></span>
		{{group_room_score.score}}/{{desired_score_per_room}}
	</div>
</header>

<main class="main">
	<p>
		Parabéns, você venceu o quarto {{ room.name }}!
	</p>
	<details class="hint">
		<summary class="hint__title">Dica para o próximo quarto</summary>
		<div class="hint__body">
			{{ next_room.hint }}
		</div>
	</details>
</main>

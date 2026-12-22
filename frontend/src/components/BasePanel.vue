<template>
    <section>
        <!-- 제목 영역: Named Slot -->
        <header>
            <slot name="header"></slot>
        </header>

        <!-- 본문 영역: 기본 Slot -->
        <slot></slot>

        <!-- 하단 영역: Named Slot -->
        <footer>
            <slot name="footer"></slot>
        </footer>
    </section>
</template>
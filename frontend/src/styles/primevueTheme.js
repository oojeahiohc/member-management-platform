import { definePreset } from '@primeuix/themes'
import Aura from '@primeuix/themes/aura'

// 사용자 정의 CSS Variable을 PrimeVue Design Token에 연결
export default definePreset(Aura, {
    semantic: {
        disabledOpacity: '1',
        focusRing: {
            width: '2px',
            color: 'var(--color-brand-primary)'
        },
        formField: {
            borderRadius: 'var(--control-radius)',
            paddingX: 'var(--space-2)',
            paddingY: 'var(--space-2)',
            focusRing: {
                width: '1px',
                style: 'solid',
                color: 'var(--color-brand-primary)',
                offset: '0',
                shadow: 'none'
            }
        },
        colorScheme: {
            light: {
                primary: {
                    color: 'var(--color-brand-primary)',
                    hoverColor: 'var(--color-brand-primary-hover)',
                    activeColor: 'var(--color-brand-primary-hover)',
                    contrastColor: 'var(--color-background-default)'
                },
                text: {
                    color: 'var(--color-text-primary)',
                    mutedColor: 'var(--color-text-secondary)'
                },
                content: {
                    background: 'var(--color-background-surface)',
                    borderColor: 'var(--color-border-default)'
                },
                formField: {
                    background: 'var(--color-background-surface)',
                    disabledBackground: 'var(--color-background-default)',
                    color: 'var(--color-text-strong)',
                    disabledColor: 'var(--color-text-strong)',
                    placeholderColor: 'var(--color-text-secondary)',
                    invalidPlaceholderColor: 'var(--color-text-secondary)',
                    borderColor: 'var(--color-border-default)',
                    hoverBorderColor: 'var(--color-border-default)',
                    focusBorderColor: 'var(--color-brand-primary)',
                    invalidBorderColor: 'var(--color-status-error)',
                    shadow: 'none'
                }
            }
        }
    },
    components: {
        button: {
            root: {
                gap: 'var(--space-1)',
                paddingX: 'var(--space-4)',
                paddingY: 'var(--space-1)',
                label: {
                    fontWeight: 'var(--font-weight-regular)'
                }
            },
            colorScheme: {
                light: {
                    root: {
                        secondary: {
                            background: 'var(--color-brand-secondary)',
                            hoverBackground: 'var(--color-brand-secondary)',
                            activeBackground: 'var(--color-brand-secondary)',
                            color: 'var(--color-text-primary)',
                            hoverColor: 'var(--color-text-primary)',
                            activeColor: 'var(--color-text-primary)'
                        },
                        danger: {
                            background: 'var(--color-status-error)',
                            hoverBackground: 'var(--color-status-error)',
                            activeBackground: 'var(--color-status-error)',
                            color: 'var(--color-text-primary)',
                            hoverColor: 'var(--color-text-primary)',
                            activeColor: 'var(--color-text-primary)'
                        }
                    },
                    link: {
                        color: 'var(--color-brand-secondary)',
                        hoverColor: 'var(--color-brand-secondary)',
                        activeColor: 'var(--color-brand-secondary)'
                    }
                }
            }
        },
        message: {
            text: {
                fontWeight: 'var(--font-weight-regular)',
                sm: {
                    fontSize: 'var(--font-size-caption)'
                }
            },
            colorScheme: {
                light: {
                    success: {
                        simple: {
                            color: 'var(--color-status-success)'
                        }
                    },
                    error: {
                        simple: {
                            color: 'var(--color-status-error)'
                        }
                    }
                }
            }
        }
    }
})
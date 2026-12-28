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
                    activeColor: 'var(--color-brand-primary-active)',
                    contrastColor: 'var(--color-background-surface)'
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
                    borderColor: 'var(--color-border-control)',
                    hoverBorderColor: 'var(--color-brand-primary)',
                    focusBorderColor: 'var(--color-brand-primary)',
                    invalidBorderColor: 'var(--color-text-error)',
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
                            hoverBackground: 'var(--color-brand-secondary-hover)',
                            activeBackground: 'var(--color-brand-secondary-active)',
                            borderColor: 'var(--color-brand-secondary)',
                            hoverBorderColor: 'var(--color-brand-secondary-hover)',
                            activeBorderColor: 'var(--color-brand-secondary-active)',
                            color: 'var(--color-text-primary)',
                            hoverColor: 'var(--color-text-primary)',
                            activeColor: 'var(--color-text-primary)'
                        },
                        danger: {
                            background: 'var(--color-status-error)',
                            hoverBackground: 'var(--color-danger-hover)',
                            activeBackground: 'var(--color-danger-active)',
                            borderColor: 'var(--color-status-error)',
                            hoverBorderColor: 'var(--color-danger-hover)',
                            activeBorderColor: 'var(--color-danger-active)',
                            color: 'var(--color-text-primary)',
                            hoverColor: 'var(--color-text-primary)',
                            activeColor: 'var(--color-text-primary)'
                        }
                    },
                    link: {
                        color: 'var(--color-brand-primary-hover)',
                        hoverColor: 'var(--color-brand-primary-active)',
                        activeColor: 'var(--color-brand-primary-active)'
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
                            color: 'var(--color-text-success)'
                        }
                    },
                    error: {
                        simple: {
                            color: 'var(--color-text-error)'
                        }
                    }
                }
            }
        }
    }
})

import type { Directive } from 'vue'

/** Wipes a large section title into view the first time it is scrolled to. */
export const vReveal: Directive<HTMLElement> = {
  mounted(el) {
    el.classList.add('reveal')
    const observer = new IntersectionObserver(([entry]) => {
      if (!entry.isIntersecting) return
      el.classList.add('is-in')
      observer.disconnect()
    }, { rootMargin: '0px 0px -12% 0px' })
    observer.observe(el)
  },
}

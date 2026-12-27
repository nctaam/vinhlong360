export default defineNuxtPlugin(async () => {
  const { fetchMe, user } = useAuth()
  const hasAuthCookie = useState<boolean>('auth-has-cookie', () =>
    import.meta.server
      ? Boolean(useRequestHeaders(['cookie']).cookie?.includes('vl360_token='))
      : false,
  )
  if (import.meta.server) {
    hasAuthCookie.value = Boolean(useRequestHeaders(['cookie']).cookie?.includes('vl360_token='))
  }
  if (hasAuthCookie.value && !user.value) {
    await fetchMe()
  }
})

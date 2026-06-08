import { defineStore } from 'pinia'

export const useUserStore = defineStore('user', {
  state: () => ({
    id: '001',
    name: '张三'
  }),
  actions: {
    setUser(id, name) {
      this.id = id
      this.name = name
    }
  }
})
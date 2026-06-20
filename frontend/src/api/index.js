import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
  timeout: 30000,
})

export default {
  getCandidates(params) {
    return api.get('/candidates', { params })
  },
  getCandidate(id) {
    return api.get(`/candidates/${id}`)
  },
  createCandidate(data) {
    return api.post('/candidates', data)
  },
  updateCandidate(id, data) {
    return api.put(`/candidates/${id}`, data)
  },
  deleteCandidate(id) {
    return api.delete(`/candidates/${id}`)
  },
  getCombos() {
    return api.get('/candidates/combos')
  },

  getBatches(params) {
    return api.get('/batches', { params })
  },
  getBatch(id) {
    return api.get(`/batches/${id}`)
  },
  createBatch(data) {
    return api.post('/batches', data)
  },
  updateBatch(id, data) {
    return api.put(`/batches/${id}`, data)
  },
  deleteBatch(id) {
    return api.delete(`/batches/${id}`)
  },

  uploadPhoto(candidateId, file) {
    const formData = new FormData()
    formData.append('file', file)
    return api.post(`/photos/upload/${candidateId}`, formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    })
  },
}

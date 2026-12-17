export type UserRole = "RECRUITER" | "ADMIN"

export interface User {
  id: string
  full_name: string
  email: string
  role: UserRole
  is_active: boolean
  created_at: string
  updated_at?: string | null
}

export interface AuthState {
  user: User | null
  token: string | null
  isAuthenticated: boolean
  isLoading: boolean
  setAuth: (user: User, token: string) => void
  login: (token: string) => void
  logout: () => void
  setUser: (user: User) => void
}

export interface Job {
  id: string
  company_id: string
  recruiter_id: string
  title: string
  description: string
  location?: string | null
  employment_type?: string | null
  experience_level?: string | null
  required_skills: string[]
  preferred_skills: string[]
  minimum_experience?: number | null
  maximum_experience?: number | null
  status: string
  created_at: string
  updated_at?: string | null
}

export interface JobCreateInput {
  company_id: string
  title: string
  description: string
  location?: string
  employment_type?: string
  experience_level?: string
  required_skills?: string[]
  preferred_skills?: string[]
  minimum_experience?: number
  maximum_experience?: number
  status?: string
}

export interface JobUpdateInput {
  title?: string
  description?: string
  location?: string
  employment_type?: string
  experience_level?: string
  required_skills?: string[]
  preferred_skills?: string[]
  minimum_experience?: number
  maximum_experience?: number
  status?: string
}

export interface Candidate {
  id: string
  full_name: string
  email: string
  phone?: string | null
  location?: string | null
  total_experience?: number | null
  education: Record<string, unknown>[]
  skills: string[]
  created_at: string
  updated_at?: string | null
}

export interface CandidateCreateInput {
  full_name: string
  email: string
  phone?: string
  location?: string
  total_experience?: number
  education?: Record<string, unknown>[]
  skills?: string[]
}

export interface CandidateUpdateInput {
  full_name?: string
  email?: string
  phone?: string
  location?: string
  total_experience?: number
  education?: Record<string, unknown>[]
  skills?: string[]
}

export interface Company {
  id: string
  name: string
  description?: string | null
  website?: string | null
  industry?: string | null
  email?: string | null
  phone?: string | null
  location?: string | null
  recruiter_id: string
  total_jobs: number
  active_jobs: number
  draft_jobs: number
  closed_jobs: number
  created_at: string
  updated_at?: string | null
}

export interface CompanyCreateInput {
  name: string
  description?: string
  website?: string
  industry?: string
  email?: string
  phone?: string
  location?: string
}

export interface CompanyUpdateInput {
  name?: string
  description?: string
  website?: string
  industry?: string
  email?: string
  phone?: string
  location?: string
}

export interface Application {
  id: string
  job_id: string
  candidate_id: string
  resume_id?: string | null
  application_status: string
  created_at: string
  updated_at?: string | null
}

export interface ApplicationCreateInput {
  job_id: string
  candidate_id: string
  resume_id?: string
  application_status?: string
}

export interface ApplicationUpdateInput {
  application_status: string
}

export interface UserUpdateInput {
  full_name?: string
  email?: string
}

export interface LoginCredentials {
  email: string
  password: string
}

export interface RegisterInput {
  full_name: string
  email: string
  password: string
  role?: UserRole
}

export interface AuthResponse {
  id: string
  email: string
  role: string
  message: string
}

export interface TokenResponse {
  access_token: string
  token_type: string
}

export interface Resume {
  id: string
  candidate_id: string
  original_filename: string
  file_type: string
  extracted_text?: string | null
  processing_status: string
  extracted_full_name?: string | null
  extracted_email?: string | null
  extracted_phone?: string | null
  extracted_skills: string[]
  extracted_education: Record<string, unknown>[]
  extracted_experience: Record<string, unknown>[]
  extracted_years_of_experience?: number | null
  uploaded_at: string
  updated_at?: string | null
}

export interface ResumeListItem {
  id: string
  candidate_id: string
  original_filename: string
  file_type: string
  processing_status: string
  uploaded_at: string
}

export interface ResumeUploadResponse {
  id: string
  candidate_id: string
  original_filename: string
  file_type: string
  processing_status: string
  message: string
  uploaded_at: string
}

export interface ResumeStatusResponse {
  id: string
  processing_status: string
  updated_at?: string | null
}

export interface ResumeUploadInput {
  file: File
  candidate_id?: string
}

export interface PaginationParams {
  skip?: number
  limit?: number
}

export interface ApiError {
  detail: string
  status_code?: number
}

export interface ScoreBreakdown {
  skills_score: number
  experience_score: number
  education_score: number
  explanation?: string | null
}

export interface JobAnalysis {
  id: string
  job_id: string
  analysis_version: string
  raw_description?: string | null
  extracted_required_skills: string[]
  extracted_preferred_skills: string[]
  extracted_experience_level?: string | null
  extracted_minimum_experience?: number | null
  extracted_maximum_experience?: number | null
  extracted_key_responsibilities: string[]
  extracted_qualifications: string[]
  created_at: string
  updated_at?: string | null
}

export interface MatchResult {
  id: string
  job_id: string
  candidate_id: string
  overall_score: number
  skills_score: number
  experience_score: number
  education_score: number
  explanation?: string | null
  matched_skills: string[]
  missing_skills: string[]
  candidate_skills: string[]
  job_required_skills: string[]
  created_at: string
  updated_at?: string | null
}

export interface MatchResponse {
  job_id: string
  matches: MatchResult[]
  total: number
}

export interface MatchRequest {
  candidate_ids?: string[]
  limit?: number
}

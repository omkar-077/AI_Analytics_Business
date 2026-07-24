import { useEffect, useState } from 'react'
import { useSearchParams, Link } from 'react-router-dom'
import { CheckCircle2, XCircle, Loader2 } from 'lucide-react'
import { AuthLayout } from '@/components/layout/AuthLayout'
import { Button } from '@/components/ui/button'
import { Card, CardContent } from '@/components/ui/card'
import { authApi } from '@/lib/api'

export default function VerifyEmailPage() {
  const [searchParams] = useSearchParams()
  const token = searchParams.get('token') || ''
  const [status, setStatus] = useState<'loading' | 'success' | 'error'>('loading')

  useEffect(() => {
    if (!token) {
      setStatus('error')
      return
    }

    authApi
      .verifyEmail(token)
      .then(() => setStatus('success'))
      .catch(() => setStatus('error'))
  }, [token])

  return (
    <AuthLayout title="Email Verification" subtitle="Confirming your email address">
      <Card>
        <CardContent className="pt-6 text-center">
          {status === 'loading' && (
            <>
              <Loader2 className="h-12 w-12 text-violet-400 mx-auto mb-4 animate-spin" />
              <p className="text-muted-foreground">Verifying your email...</p>
            </>
          )}
          {status === 'success' && (
            <>
              <CheckCircle2 className="h-12 w-12 text-green-400 mx-auto mb-4" />
              <p className="text-muted-foreground mb-6">Your email has been verified successfully!</p>
              <Link to="/login">
                <Button className="w-full">Sign in</Button>
              </Link>
            </>
          )}
          {status === 'error' && (
            <>
              <XCircle className="h-12 w-12 text-red-400 mx-auto mb-4" />
              <p className="text-muted-foreground mb-6">
                Invalid or expired verification link. Please request a new one.
              </p>
              <Link to="/login">
                <Button variant="outline" className="w-full">Back to Sign in</Button>
              </Link>
            </>
          )}
        </CardContent>
      </Card>
    </AuthLayout>
  )
}

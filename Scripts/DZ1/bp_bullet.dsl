(event `self.ReceiveBeginPlay`
  (`Actor.SetLifeSpan` :`InLifespan` 3.0))

(event `self.ProjectileMovement.OnProjectileStop`
  (params (ImpactResult))
  (bind (_b _io _t _d _loc point _n normal) (`GameplayStatics.BreakHitResult` ImpactResult))
  (`NiagaraFunctionLibrary.SpawnSystemAtLocation` :`SystemTemplate` (`self.ImpactEffect`) :`Location` (+ point (* normal 4.0)) :`Rotation` (`KismetMathLibrary.MakeRotFromZ` normal))
  (`SceneComponent.SetVisibility` :`self` (`self.BulletMesh`) :`bNewVisibility` false)
  (`ActorComponent.Deactivate` :`self` (`self.Trail`))
  (`Actor.SetLifeSpan` :`InLifespan` 0.3))

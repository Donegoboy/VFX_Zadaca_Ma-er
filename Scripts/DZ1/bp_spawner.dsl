(event `self.ReceiveBeginPlay`
  (`self.EnableInput` self (`GameplayStatics.GetPlayerController` 0))
  (`KismetSystemLibrary.PrintString` "DZ1 demo: aim at a wall | 1 = NS_BulletImpact | 2 = NS_BulletImpact_Heavy" :`Duration` 600.0))

(event `Key|One`
  (:`Pressed` (`self.FireImpact` "/Game/VFX/DZ1/NS_BulletImpact.NS_BulletImpact")))

(event `Key|Two`
  (:`Pressed` (`self.FireImpact` "/Game/VFX/DZ1/NS_BulletImpact_Heavy.NS_BulletImpact_Heavy")))

(fn `FireImpact`
  (params (Effect :type "NiagaraSystem Object Reference"))
  (bind cam (`GameplayStatics.GetPlayerCameraManager` 0))
  (bind start (`PlayerCameraManager.GetCameraLocation` cam))
  (bind fwd (`KismetMathLibrary.GetForwardVector` (`PlayerCameraManager.GetCameraRotation` cam)))
  (bind (hit didhit) (`KismetSystemLibrary.LineTraceSingle` :`Start` start :`End` (+ start (* fwd 10000.0)) :`TraceChannel` "TraceTypeQuery1"))
  (if didhit
    (bind (_b _io _t _d _loc point _n normal) (`GameplayStatics.BreakHitResult` hit))
    (`NiagaraFunctionLibrary.SpawnSystemAtLocation` :`SystemTemplate` Effect :`Location` (+ point (* normal 4.0)) :`Rotation` (`KismetMathLibrary.MakeRotFromZ` normal))))
